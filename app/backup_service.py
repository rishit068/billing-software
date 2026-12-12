import os
import zipfile
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

from app.config import BASE_DIR, DATA_DIR, PDF_DIR, BACKUP_DIR, DB_PATH

def create_backup() -> Path:
    """
    Creates a zip backup containing:
    1. The SQLite database file (billing.db)
    2. All generated PDF invoice copies in data/generated_pdfs/
    Saves to backups/backup_YYYY-MM-DD_HHMM.zip.
    """
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    zip_filename = f"backup_{timestamp}.zip"
    zip_path = BACKUP_DIR / zip_filename

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        # 1. Add SQLite DB
        if DB_PATH.exists():
            zipf.write(DB_PATH, arcname=f"data/{DB_PATH.name}")

        # 2. Add generated PDFs
        if PDF_DIR.exists():
            for pdf_file in PDF_DIR.glob("*.pdf"):
                zipf.write(pdf_file, arcname=f"generated_pdfs/{pdf_file.name}")

    return zip_path

def list_backups() -> List[Dict[str, Any]]:
    """Returns a sorted list of past backups (newest first)."""
    if not BACKUP_DIR.exists():
        return []
    
    backups = []
    for f in sorted(BACKUP_DIR.glob("backup_*.zip"), key=os.path.getmtime, reverse=True):
        stat = f.stat()
        size_kb = round(stat.st_size / 1024, 1)
        created_dt = datetime.fromtimestamp(stat.st_mtime)
        backups.append({
            "filename": f.name,
            "size_kb": size_kb,
            "created_at": created_dt.strftime("%Y-%m-%d %H:%M:%S"),
            "path": str(f.resolve())
        })
    return backups
