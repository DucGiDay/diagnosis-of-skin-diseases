"""Phần model. Có file skin_model.onnx trong thư mục dữ liệu thì dùng model thật, không có thì mô phỏng."""
import random

import numpy as np
import onnxruntime
from PIL import Image

from database import DATA_DIR

# Tạo bằng training/export_onnx.ipynb. File khoảng 1,2 GB nên không đưa lên git.
MODEL_FILE = DATA_DIR / "skin_model.onnx"

if MODEL_FILE.exists():
    MODEL_NAME = "DermFM-Zero"
    session = onnxruntime.InferenceSession(str(MODEL_FILE))
else:
    MODEL_NAME = "mô phỏng"
    session = None

# Thứ tự đầu ra của model, phải giống LABELS trong notebook train. Đổi thứ tự là sai hết kết quả.
MODEL_OUTPUTS = ["melanoma", "nevus", "basal cell carcinoma", "squamous cell carcinoma",
                 "actinic keratosis", "benign keratosis", "dermatofibroma", "vascular lesion",
                 "healthy", "invalid"]

LABELS = {
    "melanoma": "Ung thư hắc tố",
    "basal cell carcinoma": "Ung thư biểu mô tế bào đáy",
    "squamous cell carcinoma": "Ung thư biểu mô tế bào vảy",
    "actinic keratosis": "Dày sừng quang hóa",
    "nevus": "Nốt ruồi",
    "benign keratosis": "Dày sừng lành tính",
    "dermatofibroma": "U xơ da",
    "vascular lesion": "Tổn thương mạch máu",
    "healthy": "Không thấy dấu hiệu bất thường",
    "invalid": "Ảnh không phù hợp",
}

CANCER = {"melanoma", "basal cell carcinoma", "squamous cell carcinoma"}
# Dày sừng quang hóa có thể tiến triển thành ung thư nên cũng cần đi khám.
SEE_DOCTOR = CANCER | {"actinic keratosis"}

# Tổng xác suất ung thư từ mức này thì cảnh báo. Đây là mức cao nhất vẫn cảnh báo được
# ít nhất 95% ảnh ung thư trên tập val, chọn bằng training/choose_warning_level.ipynb.
CANCER_WARNING_LEVEL = 0.15


def prepare(image):
    """Thu cạnh ngắn về 224 rồi cắt ô vuông ở giữa, giống lúc train."""
    scale = 224 / min(image.size)
    width, height = [max(224, int(side * scale)) for side in image.size]
    left, top = round((width - 224) / 2), round((height - 224) / 2)
    image = image.resize((width, height), Image.BICUBIC).crop((left, top, left + 224, top + 224))
    pixels = np.asarray(image, np.float32) / 255
    return pixels.transpose(2, 0, 1)[None]  # model nhận (số ảnh, màu, cao, rộng)


def predict(image):
    """Nhận ảnh PIL, trả về xác suất của từng nhãn: {"melanoma": 0.7, ...}"""
    if session is None:
        return simulate(image)
    scores = session.run(None, {"image": prepare(image)})[0][0]
    return dict(zip(MODEL_OUTPUTS, scores.tolist()))


def simulate(image):
    # Dùng nội dung ảnh làm hạt giống để cùng một ảnh luôn cho cùng kết quả.
    rng = random.Random(image.tobytes())
    scores = [rng.random() ** 6 for _ in LABELS]
    return {label: score / sum(scores) for label, score in zip(LABELS, scores)}


def cancer_warning(probabilities):
    """Câu cảnh báo khi nhãn cao nhất không phải ung thư nhưng xác suất ung thư vẫn đáng kể."""
    label = max(probabilities, key=probabilities.get)
    risk = sum(probabilities[name] for name in CANCER)
    if label in CANCER or risk < CANCER_WARNING_LEVEL:
        return ""
    return (f"Lưu ý: hệ thống ước tính khả năng ung thư da là {risk:.0%}, "
            "dù kết quả chính không phải ung thư. Bạn nên đi khám bác sĩ da liễu sớm để được kiểm tra.")


def should_see_doctor(probabilities):
    label = max(probabilities, key=probabilities.get)
    return label in SEE_DOCTOR or cancer_warning(probabilities) != ""


def get_advice(probabilities):
    label = max(probabilities, key=probabilities.get)
    warning = cancer_warning(probabilities)
    if label == "invalid":
        return f"Hãy chụp lại rõ vùng da cần xem, đủ sáng và không bị mờ. {warning}".strip()
    if warning:
        return warning
    if label in SEE_DOCTOR:
        return "Nên đi khám bác sĩ da liễu sớm để được kiểm tra."
    return "Nếu vùng da thay đổi hoặc bạn lo lắng, hãy đi khám."
