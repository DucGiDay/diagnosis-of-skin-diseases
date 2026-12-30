"""Đăng ký, đăng nhập và kiểm tra quyền."""
import sqlite3

import bcrypt
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

from database import get_db, now

router = APIRouter(prefix="/api")


class Account(BaseModel):
    username: str
    password: str


def create_user(db, username, password, role="user"):
    username = username.strip()
    if not 3 <= len(username) <= 30:
        raise HTTPException(400, "Tên đăng nhập cần từ 3 đến 30 ký tự.")
    if len(password) < 8:
        raise HTTPException(400, "Mật khẩu cần ít nhất 8 ký tự.")
    if len(password.encode()) > 72:  # giới hạn của bcrypt
        raise HTTPException(400, "Mật khẩu quá dài.")
    try:
        cursor = db.execute(
            "INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?)",
            (username, bcrypt.hashpw(password.encode(), bcrypt.gensalt()), role, now()),
        )
        db.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Tên đăng nhập đã có người dùng.")
    return cursor.lastrowid


def check_not_locked(user):
    if user["locked"]:
        raise HTTPException(403, "Tài khoản đã bị khóa. Hãy liên hệ quản trị viên.")


def current_user(request: Request, db=Depends(get_db)):
    """Thêm Depends(current_user) vào API nào thì API đó bắt buộc đăng nhập."""
    user = db.execute(
        "SELECT * FROM users WHERE id = ?", (request.session.get("user_id"),)
    ).fetchone()
    if user is None:
        raise HTTPException(401, "Bạn cần đăng nhập.")
    check_not_locked(user)
    return user


def current_admin(user=Depends(current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Bạn không có quyền vào phần này.")
    return user


@router.post("/signup")
def signup(account: Account, request: Request, db=Depends(get_db)):
    request.session["user_id"] = create_user(db, account.username, account.password)
    return {"username": account.username.strip(), "role": "user"}


@router.post("/login")
def login(account: Account, request: Request, db=Depends(get_db)):
    user = db.execute(
        "SELECT * FROM users WHERE username = ?", (account.username.strip(),)
    ).fetchone()
    password = account.password.encode()[:72]
    if user is None or not bcrypt.checkpw(password, user["password_hash"]):
        raise HTTPException(401, "Sai tên đăng nhập hoặc mật khẩu.")
    check_not_locked(user)
    request.session["user_id"] = user["id"]
    return {"username": user["username"], "role": user["role"]}


@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return {"ok": True}


@router.get("/me")
def me(user=Depends(current_user)):
    return {"username": user["username"], "role": user["role"]}
