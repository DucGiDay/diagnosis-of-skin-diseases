"""Lưu, đọc, xóa ảnh người dùng.

Có khai SUPABASE_URL và SUPABASE_KEY thì ảnh nằm trên Supabase Storage, không khai thì nằm trong data/images.
"""
import logging
import os

import httpx
from fastapi import HTTPException

from database import IMAGE_DIR

SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
BUCKET = "/storage/v1/object/skin-images"  # bucket phải để riêng tư (private)


def call_supabase(method, path, **options):
    headers = {"apikey": SUPABASE_KEY, **options.pop("headers", {})}
    try:
        response = httpx.request(method, SUPABASE_URL + path, headers=headers, timeout=20, **options)
        response.raise_for_status()
    except httpx.HTTPError as error:
        logging.error("Supabase: %s", error)
        raise HTTPException(502, "Không kết nối được kho ảnh. Hãy thử lại sau.")
    return response.content


def save(name, content):
    if SUPABASE_URL:
        call_supabase("POST", f"{BUCKET}/{name}", content=content, headers={"Content-Type": "image/jpeg"})
    else:
        (IMAGE_DIR / name).write_bytes(content)


def load(name):
    if SUPABASE_URL:
        return call_supabase("GET", f"{BUCKET}/{name}")
    return (IMAGE_DIR / name).read_bytes()


def delete(name):
    if SUPABASE_URL:
        call_supabase("DELETE", BUCKET, json={"prefixes": [name]})
    else:
        (IMAGE_DIR / name).unlink(missing_ok=True)
