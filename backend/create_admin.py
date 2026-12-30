"""Tạo tài khoản admin. Chạy: python create_admin.py ten_dang_nhap"""
import sys
from getpass import getpass

from fastapi import HTTPException

from accounts import create_user
from database import connect

if len(sys.argv) != 2:
    sys.exit("Cách dùng: python create_admin.py ten_dang_nhap")
try:
    create_user(connect(), sys.argv[1], getpass("Mật khẩu: "), role="admin")
    print("Đã tạo admin", sys.argv[1])
except HTTPException as error:
    sys.exit(error.detail)
