"""Vết da mà người dùng theo dõi theo thời gian."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from accounts import current_user
from database import get_db

router = APIRouter(prefix="/api")

BODY_PARTS = ["Đầu và mặt", "Cổ", "Ngực", "Bụng", "Lưng",
              "Tay trái", "Tay phải", "Chân trái", "Chân phải", "Khác"]


class Lesion(BaseModel):
    name: str
    body_part: str


def check_lesion(lesion: Lesion):
    lesion.name = lesion.name.strip()
    if not 1 <= len(lesion.name) <= 50:
        raise HTTPException(400, "Tên vết da cần từ 1 đến 50 ký tự.")
    if lesion.body_part not in BODY_PARTS:
        raise HTTPException(400, "Hãy chọn vị trí trên cơ thể trong danh sách.")
    return lesion


def get_own_lesion(lesion_id: int, user=Depends(current_user), db=Depends(get_db)):
    """Chỉ trả về vết da của chính người đang đăng nhập."""
    row = db.execute(
        "SELECT id, name, body_part FROM lesions WHERE id = ? AND user_id = ?",
        (lesion_id, user["id"]),
    ).fetchone()
    if row is None:
        raise HTTPException(404, "Không tìm thấy vết da này.")
    return row


@router.get("/body-parts")
def list_body_parts():
    return BODY_PARTS


@router.get("/lesions")
def list_lesions(user=Depends(current_user), db=Depends(get_db)):
    rows = db.execute(
        """SELECT lesions.id, name, body_part,
                  COUNT(predictions.id) AS image_count,
                  MAX(predictions.id) AS latest_id,
                  MAX(predictions.created_at) AS latest_at
           FROM lesions LEFT JOIN predictions ON predictions.lesion_id = lesions.id
           WHERE lesions.user_id = ?
           GROUP BY lesions.id ORDER BY lesions.id DESC""",
        (user["id"],),
    )
    result = []
    for row in rows:
        lesion = dict(row)
        latest_id = lesion.pop("latest_id")
        lesion["image_url"] = f"/api/predictions/{latest_id}/image" if latest_id else None
        result.append(lesion)
    return result


@router.post("/lesions")
def create_lesion(lesion: Lesion = Depends(check_lesion), user=Depends(current_user), db=Depends(get_db)):
    cursor = db.execute(
        "INSERT INTO lesions (user_id, name, body_part) VALUES (?, ?, ?)",
        (user["id"], lesion.name, lesion.body_part),
    )
    db.commit()
    return {"id": cursor.lastrowid, "name": lesion.name, "body_part": lesion.body_part}


@router.get("/lesions/{lesion_id}")
def get_lesion(row=Depends(get_own_lesion)):
    return dict(row)


@router.put("/lesions/{lesion_id}")
def update_lesion(lesion: Lesion = Depends(check_lesion), row=Depends(get_own_lesion), db=Depends(get_db)):
    db.execute(
        "UPDATE lesions SET name = ?, body_part = ? WHERE id = ?",
        (lesion.name, lesion.body_part, row["id"]),
    )
    db.commit()
    return {"id": row["id"], "name": lesion.name, "body_part": lesion.body_part}


@router.delete("/lesions/{lesion_id}")
def delete_lesion(row=Depends(get_own_lesion), db=Depends(get_db)):
    """Chỉ xóa vết da. Các kết quả đã gắn vẫn còn trong lịch sử."""
    db.execute("DELETE FROM lesions WHERE id = ?", (row["id"],))
    db.commit()
    return {"ok": True}
