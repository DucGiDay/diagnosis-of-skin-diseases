"""Kết nối SQLite. Dữ liệu và ảnh nằm trong thư mục data/."""
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DATA_DIR = Path(os.getenv("DATA_DIR", Path(__file__).parent / "data"))
IMAGE_DIR = DATA_DIR / "images"
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

TABLES = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash BLOB NOT NULL,
    role TEXT NOT NULL,                 -- 'user' hoặc 'admin'
    locked INTEGER NOT NULL DEFAULT 0,  -- 1 là đã khóa
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS lesions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    name TEXT NOT NULL,
    body_part TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    lesion_id INTEGER REFERENCES lesions(id) ON DELETE SET NULL,  -- trống nếu chưa gắn vết da
    image_name TEXT NOT NULL,
    label TEXT NOT NULL,
    probabilities TEXT NOT NULL,        -- JSON: xác suất của từng nhãn
    model_name TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS articles (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    source TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""


def connect():
    # FastAPI có thể mở và đóng kết nối ở hai luồng khác nhau trong cùng một request.
    db = sqlite3.connect(DATA_DIR / "app.db", check_same_thread=False)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def get_db():
    """Mỗi request dùng một kết nối riêng, xong thì đóng."""
    db = connect()
    try:
        yield db
    finally:
        db.close()


def now():
    """Thời gian lưu trong database luôn là giờ UTC."""
    return datetime.now(timezone.utc).isoformat()


db = connect()
db.executescript(TABLES)
db.close()
