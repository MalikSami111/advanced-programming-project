# meddata/storage.py
import sqlite3
from pathlib import Path
import hashlib
import shutil
from datetime import datetime
from typing import Optional

DB_SCHEMA = """
CREATE TABLE IF NOT EXISTS downloaded_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT,
    md5 TEXT UNIQUE,
    downloaded_at TEXT
);
CREATE TABLE IF NOT EXISTS error_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT,
    md5 TEXT,
    errors TEXT,
    guid TEXT,
    logged_at TEXT
);
"""

class Storage:
    def __init__(self, db_path: str = "meddata.db", archive_root: str = "archive"):
        self.db_path = Path(db_path)
        self.archive_root = Path(archive_root)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.executescript(DB_SCHEMA)
        self.conn.commit()
        self.archive_root.mkdir(parents=True, exist_ok=True)

    def compute_md5(self, path: Path) -> str:
        h = hashlib.md5()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()

    def is_seen(self, md5: str) -> bool:
        cur = self.conn.execute("SELECT 1 FROM downloaded_files WHERE md5 = ?", (md5,))
        return cur.fetchone() is not None

    def mark_seen(self, filename: str, md5: str):
        self.conn.execute("INSERT OR IGNORE INTO downloaded_files (filename, md5, downloaded_at) VALUES (?, ?, datetime('now'))", (filename, md5))
        self.conn.commit()

    def store_valid_file(self, src_path: Path) -> Path:
        """
        Moves/copies src_path into archive/YYYY/MM/DD/HHMMSS/<filename>
        Returns new path.
        """
        ts = datetime.utcnow().strftime("%Y/%m/%d/%H%M%S")
        dest_dir = self.archive_root.joinpath(*ts.split("/"))
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / src_path.name
        shutil.copy2(src_path, dest)
        md5 = self.compute_md5(dest)
        self.mark_seen(dest.name, md5)
        return dest

    def log_error(self, src_path: Path, errors: list, guid: Optional[str] = None):
        md5 = None
        try:
            md5 = self.compute_md5(src_path)
        except Exception:
            md5 = None
        errors_text = "\n".join(errors)
        self.conn.execute("INSERT INTO error_logs (filename, md5, errors, guid, logged_at) VALUES (?, ?, ?, ?, datetime('now'))", (src_path.name, md5, errors_text, guid))
        self.conn.commit()
        # also write a human-readable .log next to the file for quick inspection
        log_path = src_path.with_suffix(".log")
        with log_path.open("w", encoding="utf-8") as lf:
            lf.write(f"GUID: {guid or 'N/A'}\n")
            lf.write("Errors:\n")
            for e in errors:
                lf.write(f"- {e}\n")
        return log_path
