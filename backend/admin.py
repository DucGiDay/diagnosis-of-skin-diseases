"""Phần quản trị. Admin chỉ thấy số liệu tổng hợp, không xem được ảnh hay kết quả của từng người."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

import model
from accounts import current_admin
from database import get_db

router = APIRouter(prefix="/api/admin", dependencies=[Depends(current_admin)])


@router.get("/users")
def list_users(db=Depends(get_db)):
    rows = db.execute(
        "SELECT id, username, created_at, locked FROM users WHERE role = 'user' ORDER BY id DESC"
    )
    return [{**dict(row), "locked": bool(row["locked"])} for row in rows]


class LockChoice(BaseModel):
    locked: bool


@router.put("/users/{user_id}/locked")
def set_locked(user_id: int, choice: LockChoice, db=Depends(get_db)):
    cursor = db.execute(
        "UPDATE users SET locked = ? WHERE id = ? AND role = 'user'", (choice.locked, user_id)
    )
    db.commit()
    if cursor.rowcount == 0:
        raise HTTPException(404, "Không tìm thấy người dùng này.")
    return {"id": user_id, "locked": choice.locked}


@router.get("/stats")
def get_stats(db=Depends(get_db)):
    by_day = db.execute(
        """SELECT date(created_at, '+7 hours') AS day, COUNT(*) AS count
           FROM predictions GROUP BY day ORDER BY day DESC LIMIT 30"""
    ).fetchall()
    by_label = db.execute(
        "SELECT label, COUNT(*) AS count FROM predictions GROUP BY label ORDER BY count DESC"
    ).fetchall()
    return {
        "total_users": db.execute("SELECT COUNT(*) FROM users WHERE role = 'user'").fetchone()[0],
        "total_predictions": sum(row["count"] for row in by_label),
        "by_day": [dict(row) for row in reversed(by_day)],  # 30 ngày gần nhất có lượt kiểm tra
        "by_label": [{**dict(row), "name": model.LABELS[row["label"]]} for row in by_label],
    }
