"""Kiểm tra ảnh và lịch sử kết quả."""
import io
import json
import uuid

from fastapi import APIRouter, Depends, Form, HTTPException, Response, UploadFile
from PIL import Image, ImageOps
from pydantic import BaseModel

import images
import model
from accounts import current_user
from database import get_db, now
from lesions import get_own_lesion

router = APIRouter(prefix="/api/predictions")

MAX_IMAGE_BYTES = 10 * 1024 * 1024

SELECT = """SELECT predictions.*, lesions.name AS lesion_name, lesions.body_part
            FROM predictions LEFT JOIN lesions ON lesions.id = predictions.lesion_id """


def read_image(file: UploadFile):
    content = file.file.read(MAX_IMAGE_BYTES + 1)
    if len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(413, "Ảnh quá lớn, tối đa 10 MB.")
    try:
        image = Image.open(io.BytesIO(content), formats=["JPEG", "PNG", "WEBP"])
        image = ImageOps.exif_transpose(image).convert("RGB")
    except Exception:
        raise HTTPException(400, "Không đọc được ảnh. Hãy dùng ảnh JPG, PNG hoặc WEBP.")
    image.thumbnail((1600, 1600))
    return image


def get_own_prediction(prediction_id: int, user=Depends(current_user), db=Depends(get_db)):
    """Chỉ trả về kết quả của chính người đang đăng nhập."""
    row = db.execute(
        SELECT + "WHERE predictions.id = ? AND predictions.user_id = ?", (prediction_id, user["id"])
    ).fetchone()
    if row is None:
        raise HTTPException(404, "Không tìm thấy kết quả này.")
    return row


def to_json(row):
    probabilities = json.loads(row["probabilities"])
    return {
        "id": row["id"],
        "label": row["label"],
        "name": model.LABELS[row["label"]],
        "confidence": probabilities[row["label"]],
        "advice": model.get_advice(probabilities),
        "see_doctor": model.should_see_doctor(probabilities),
        "probabilities": [
            {"label": label, "name": model.LABELS[label], "value": value}
            for label, value in sorted(probabilities.items(), key=lambda item: -item[1])
        ],
        "model_name": row["model_name"],
        "created_at": row["created_at"],
        "image_url": f"/api/predictions/{row['id']}/image",
        "lesion_id": row["lesion_id"],
        "lesion_name": row["lesion_name"],
    }


@router.post("")
def create_prediction(file: UploadFile, lesion_id: int | None = Form(None),
                      user=Depends(current_user), db=Depends(get_db)):
    """Kiểm tra ảnh và lưu kết quả. Gửi kèm lesion_id nếu là ảnh mới của một vết da."""
    if lesion_id is not None:
        get_own_lesion(lesion_id, user, db)
    image = read_image(file)
    probabilities = model.predict(image)
    label = max(probabilities, key=probabilities.get)
    if label == "invalid":
        lesion_id = None

    # Lưu lại thành file mới nên thông tin ẩn trong ảnh gốc (vị trí GPS...) bị bỏ.
    image_name = f"{uuid.uuid4().hex}.jpg"
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=90)
    images.save(image_name, buffer.getvalue())

    cursor = db.execute(
        "INSERT INTO predictions"
        " (user_id, lesion_id, image_name, label, probabilities, model_name, created_at)"
        " VALUES (?, ?, ?, ?, ?, ?, ?)",
        (user["id"], lesion_id, image_name, label, json.dumps(probabilities), model.MODEL_NAME, now()),
    )
    db.commit()
    return to_json(get_own_prediction(cursor.lastrowid, user, db))


@router.get("")
def list_predictions(lesion_id: int | None = None, user=Depends(current_user), db=Depends(get_db)):
    """Mới nhất trước. Thêm ?lesion_id=... để chỉ lấy ảnh của một vết da."""
    rows = db.execute(
        SELECT + "WHERE predictions.user_id = ? ORDER BY predictions.id DESC", (user["id"],)
    )
    return [to_json(row) for row in rows if lesion_id is None or row["lesion_id"] == lesion_id]


@router.get("/{prediction_id}")
def get_prediction(row=Depends(get_own_prediction)):
    return to_json(row)


@router.get("/{prediction_id}/image")
def get_image(row=Depends(get_own_prediction)):
    return Response(images.load(row["image_name"]), media_type="image/jpeg",
                    headers={"Cache-Control": "private, no-store"})


class LesionChoice(BaseModel):
    lesion_id: int | None


@router.put("/{prediction_id}/lesion")
def set_lesion(choice: LesionChoice, row=Depends(get_own_prediction),
               user=Depends(current_user), db=Depends(get_db)):
    """Gắn kết quả vào một vết da, hoặc bỏ gắn nếu lesion_id là null."""
    if choice.lesion_id is not None:
        get_own_lesion(choice.lesion_id, user, db)
        if row["label"] == "invalid":
            raise HTTPException(400, "Ảnh không phù hợp nên không gắn vào vết da được.")
    db.execute("UPDATE predictions SET lesion_id = ? WHERE id = ?", (choice.lesion_id, row["id"]))
    db.commit()
    return to_json(get_own_prediction(row["id"], user, db))


@router.delete("/{prediction_id}")
def delete_prediction(row=Depends(get_own_prediction), db=Depends(get_db)):
    # Xóa ảnh trước. Nếu lỗi thì kết quả vẫn còn để bấm xóa lại, không để sót ảnh.
    images.delete(row["image_name"])
    db.execute("DELETE FROM predictions WHERE id = ?", (row["id"],))
    db.commit()
    return {"ok": True}
