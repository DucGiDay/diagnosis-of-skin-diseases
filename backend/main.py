"""Điểm bắt đầu của web. Chạy: uvicorn main:app --reload"""
import secrets
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

import accounts
import admin
import articles
import lesions
import predictions
import report
from database import DATA_DIR


def load_secret_key():
    """Khóa ký cookie đăng nhập, tự tạo ở lần chạy đầu tiên."""
    path = DATA_DIR / "secret.key"
    if not path.exists():
        path.write_text(secrets.token_hex(32))
    return path.read_text()


app = FastAPI(title="Hỗ trợ nhận diện bệnh ngoài da")
app.add_middleware(SessionMiddleware, secret_key=load_secret_key(), max_age=24 * 60 * 60)

for module in (accounts, predictions, lesions, report, articles, admin):
    app.include_router(module.router)

# Sau khi build giao diện, FastAPI phục vụ luôn cả web. Phần này phải nằm sau các API.
DIST = Path(__file__).parent.parent / "frontend" / "dist"
if DIST.exists():
    app.mount("/", StaticFiles(directory=DIST, html=True))
