import os
import sys
import shutil
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

from app.config import (
    BASE_DIR,
    PDF_DIR,
    COMPANY_NAME,
    COMPANY_TAGLINE,
    HEADER_BLESSING,
    CURRENCY_SYMBOL,
)
from app.database import get_company_settings

TEMPLATES_DIR = BASE_DIR / "templates"
jinja_env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))

def format_amount(value: float, with_currency: bool = True) -> str:
    """Format decimal/float matching template (e.g. 100 -> ₹100 or 100.50 -> ₹100.50)."""
    if value is None:
        return ""
    val_float = float(value)
    if val_float.is_integer():
        num_str = f"{int(val_float):,}"
    else:
        num_str = f"{val_float:,.2f}"
    return f"{CURRENCY_SYMBOL}{num_str}" if with_currency else num_str

def format_date_str(date_str: str) -> str:
    """Format YYYY-MM-DD to DD.MM.YYYY matching reference invoice."""
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%d.%m.%Y")
    except Exception:
        return date_str

def get_dynamic_layout(item_count: int) -> dict:
    """
    The company logo remains prominently large (84mm) and the top 3 blessing titles
    remain fixed at the top of the page.
    For standard products (1 to 5 items), the layout matches the template spaciousness.
    When item count grows (6 to 15 items), vertical spacing between sections and row paddings
    are compacted so that the entire invoice always fits strictly on one page.
    """
    if item_count <= 5:
        return {
            "logo_margin_top": "6mm",
            "logo_margin_bottom": "11mm",
            "meta_margin_bottom": "12mm",
            "meta_font_size": "10.5pt",
            "meta_line_height": "1.4",
            "meta_row_margin": "4px",
            "table_font_size": "10.5pt",
            "th_padding": "10px 12px",
            "td_padding": "10px 12px",
            "totals_margin_top": "14px",
            "subtotal_font_size": "10.5pt",
            "subtotal_padding": "9px 0",
            "total_font_size": "10.5pt",
            "total_padding": "9px 0",
        }
    elif item_count <= 10:
        return {
            "logo_margin_top": "4mm",
            "logo_margin_bottom": "6mm",
            "meta_margin_bottom": "8mm",
            "meta_font_size": "10pt",
            "meta_line_height": "1.3",
            "meta_row_margin": "3px",
            "table_font_size": "10pt",
            "th_padding": "7px 10px",
            "td_padding": "6px 10px",
            "totals_margin_top": "10px",
            "subtotal_font_size": "10pt",
            "subtotal_padding": "6px 0",
            "total_font_size": "10pt",
            "total_padding": "6px 0",
        }
    else:  # 11 to 15 items
        return {
            "logo_margin_top": "2mm",
            "logo_margin_bottom": "4mm",
            "meta_margin_bottom": "5mm",
            "meta_font_size": "9pt",
            "meta_line_height": "1.2",
            "meta_row_margin": "2px",
            "table_font_size": "9pt",
            "th_padding": "5px 8px",
            "td_padding": "4px 8px",
            "totals_margin_top": "6px",
            "subtotal_font_size": "9pt",
            "subtotal_padding": "4px 0",
            "total_font_size": "9pt",
            "total_padding": "4px 0",
        }

def render_invoice_html(invoice_data: dict, items_data: list) -> str:
    """Render HTML for invoice template."""
    template = jinja_env.get_template("invoice_pdf.html")
    logo_path = BASE_DIR / "static" / "images" / "logo.png"
    logo_uri = logo_path.as_uri()

    formatted_items = []
    for itm in items_data:
        formatted_items.append({
            "product_name": itm["product_name"],
            "unit_price_formatted": format_amount(itm["unit_price"], with_currency=False),
            "quantity": itm["quantity"],
            "line_total_formatted": format_amount(itm["line_total"], with_currency=True),
        })

    invoice_formatted = {
        "receipt_no": invoice_data["receipt_no"],
        "issued_to": invoice_data["issued_to"],
        "invoice_date_formatted": format_date_str(invoice_data["invoice_date"]),
        "subtotal_formatted": format_amount(invoice_data["subtotal"], with_currency=True),
        "courier_charge_formatted": format_amount(invoice_data.get("courier_charge", 0), with_currency=True),
        "courier_charge": float(invoice_data.get("courier_charge", 0) or 0),
        "courier_collected": bool(invoice_data.get("courier_collected", True)),
        "total_formatted": format_amount(invoice_data["total"], with_currency=True),
    }

    layout = get_dynamic_layout(len(items_data))

    # Load footer lines dynamically from the database
    cs = get_company_settings()

    company = {
        "name": COMPANY_NAME,
        "tagline": COMPANY_TAGLINE,
        "blessing": HEADER_BLESSING,
        "footer_line_1": cs.get("footer_line_1", ""),
        "footer_line_2": cs.get("footer_line_2", ""),
        "footer_line_3": cs.get("footer_line_3", ""),
    }

    return template.render(
        invoice=invoice_formatted,
        items=formatted_items,
        layout=layout,
        company=company,
        logo_uri=logo_uri,
    )

def _find_weasyprint_cli() -> str | None:
    """Locate weasyprint executable."""
    candidates = [
        "/opt/homebrew/bin/weasyprint",
        shutil.which("weasyprint"),
    ]
    for c in candidates:
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    return None

def generate_invoice_pdf(invoice_data: dict, items_data: list, save_to_disk: bool = True) -> bytes:
    """
    Renders the invoice HTML and compiles it to a single-page A4 PDF using WeasyPrint.
    Saves a copy into data/generated_pdfs/{receipt_no}.pdf.
    """
    html_content = render_invoice_html(invoice_data, items_data)
    receipt_no = invoice_data["receipt_no"]
    out_file = PDF_DIR / f"{receipt_no}.pdf"

    cli_path = _find_weasyprint_cli()
    if cli_path:
        with tempfile.NamedTemporaryFile(suffix=".html", delete=False, mode="w", encoding="utf-8") as f:
            f.write(html_content)
            temp_html = f.name
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
            temp_pdf = f.name
        try:
            cmd = [cli_path, "-u", str(BASE_DIR), temp_html, temp_pdf]
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode != 0:
                raise RuntimeError(f"WeasyPrint CLI error: {res.stderr}")
            with open(temp_pdf, "rb") as f:
                pdf_bytes = f.read()
        finally:
            if os.path.exists(temp_html):
                os.unlink(temp_html)
            if os.path.exists(temp_pdf):
                os.unlink(temp_pdf)
    else:
        import weasyprint
        html_obj = weasyprint.HTML(string=html_content, base_url=str(BASE_DIR))
        pdf_bytes = html_obj.write_pdf()

    if save_to_disk:
        out_file.write_bytes(pdf_bytes)

    return pdf_bytes
