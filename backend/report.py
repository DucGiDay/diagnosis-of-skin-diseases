"""Phiếu PDF để người dùng mang đi khám."""
import io
import json
from datetime import datetime, timedelta, timezone

import font_roboto
from fastapi import APIRouter, Depends, HTTPException, Response
from fpdf import FPDF

import images
import model
from accounts import current_user
from database import get_db
from lesions import get_own_lesion
from predictions import SELECT, get_own_prediction

router = APIRouter(prefix="/api")

VIETNAM = timezone(timedelta(hours=7))
DISCLAIMER = ("Hệ thống hỗ trợ chẩn đoán, kết quả chỉ mang tính tham khảo "
              "và không thay thế chẩn đoán của bác sĩ da liễu.")


def describe(row):
    """Các dòng chữ đi kèm một ảnh."""
    date = datetime.fromisoformat(row["created_at"]).astimezone(VIETNAM)
    probabilities = json.loads(row["probabilities"])
    confidence = probabilities[row["label"]]
    if row["label"] == "healthy":
        title = "Không thấy dấu hiệu bất thường trong ảnh"
    else:
        title = f"Dấu hiệu gợi ý: {model.LABELS[row['label']]}"
    details = (f"Ngày tải lên: {date:%d/%m/%Y %H:%M}\n"
               f"Mức độ tin cậy của mô hình: {confidence:.0%}\n"
               f"Mô hình: {row['model_name']}\n"
               f"{model.get_advice(probabilities)}")
    return title, details


def make_pdf(rows, lesion_name, body_part):
    pdf = FPDF(format="A4")
    pdf.add_font("Roboto", "", font_roboto.Roboto)
    pdf.add_font("Roboto", "B", font_roboto.RobotoBold)
    pdf.oversized_images = "DOWNSCALE"  # thu nhỏ ảnh để file nhẹ
    pdf.set_margin(20)
    pdf.add_page()

    def write(text, size=11, bold=False, x=20):
        pdf.set_font("Roboto", "B" if bold else "", size)
        pdf.set_x(x)
        pdf.multi_cell(0, size * 0.55, text, align="L", new_x="LMARGIN", new_y="NEXT")

    write("SkinSight", bold=True)
    write("Phiếu thông tin tham khảo", size=20, bold=True)
    pdf.ln(3)
    write(DISCLAIMER)
    if any(row["model_name"] == "mô phỏng" for row in rows):
        write("Kết quả mô phỏng, chưa dùng model thật.", bold=True)
    pdf.ln(3)
    if lesion_name:
        write(f"Vết da: {lesion_name}")
        write(f"Vị trí trên cơ thể: {body_part}")
        pdf.ln(3)

    # Mỗi ảnh là một hàng: ảnh bên trái, chữ bên phải.
    size = 80 if len(rows) == 1 else 55
    for row in rows:
        if pdf.will_page_break(size):
            pdf.add_page()
        top = pdf.get_y()
        pdf.image(io.BytesIO(images.load(row["image_name"])), x=20, y=top, w=size, h=size, keep_aspect_ratio=True)
        title, details = describe(row)
        write(title, size=12, bold=True, x=26 + size)
        pdf.ln(1)
        write(details, x=26 + size)
        pdf.set_y(top + size + 6)

    if pdf.will_page_break(50):
        pdf.add_page()
    write("Ghi chú của bác sĩ", size=12, bold=True)
    pdf.rect(20, pdf.get_y() + 2, 170, 40)
    return bytes(pdf.output())


def send_pdf(content, name):
    return Response(content, media_type="application/pdf", headers={
        "Content-Disposition": f'attachment; filename="{name}.pdf"',
        "Cache-Control": "private, no-store",
    })


@router.get("/predictions/{prediction_id}/pdf")
def prediction_pdf(row=Depends(get_own_prediction)):
    if row["label"] == "invalid":
        raise HTTPException(400, "Ảnh không phù hợp nên không xuất phiếu được.")
    return send_pdf(make_pdf([row], row["lesion_name"], row["body_part"]), f"skin-report-{row['id']}")


@router.get("/lesions/{lesion_id}/pdf")
def lesion_pdf(lesion=Depends(get_own_lesion), user=Depends(current_user), db=Depends(get_db)):
    rows = db.execute(
        SELECT + "WHERE predictions.lesion_id = ? AND predictions.user_id = ? ORDER BY predictions.id",
        (lesion["id"], user["id"]),
    ).fetchall()
    if not rows:
        raise HTTPException(400, "Vết da này chưa có ảnh nào.")
    return send_pdf(make_pdf(rows, lesion["name"], lesion["body_part"]), f"skin-spot-report-{lesion['id']}")
