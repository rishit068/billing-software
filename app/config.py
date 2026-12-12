import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

PDF_DIR = DATA_DIR / "generated_pdfs"
PDF_DIR.mkdir(parents=True, exist_ok=True)

BACKUP_DIR = BASE_DIR / "backups"
BACKUP_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "billing.db"

# Company Profile (Static)
COMPANY_NAME = "Shree Vishwakarma Industry"
COMPANY_TAGLINE = "SINCE 1969"
HEADER_BLESSING = "JAY VISHWAKARMA        JAY MATAJI        JAY DWARIKADHISH"
FOOTER_LINE_1 = "SHREE VISHWAKARMA INDUSTRIES"
FOOTER_LINE_2 = "AT.PATI RAMPAR, DIS.RAJKOT, PADDHARI – 360110"
FOOTER_LINE_3 = "MO. 93288 33371"

# Currency formatting
CURRENCY_SYMBOL = "₹"
