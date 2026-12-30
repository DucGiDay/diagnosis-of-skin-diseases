"""Phần model. Hiện là model GIẢ để dựng web, sau này chỉ cần thay hàm predict()."""
import random

MODEL_NAME = "mô phỏng"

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

# Ba nhóm ung thư và dày sừng quang hóa (có thể tiến triển thành ung thư).
SEE_DOCTOR = {"melanoma", "basal cell carcinoma", "squamous cell carcinoma", "actinic keratosis"}


def predict(image):
    """Nhận ảnh PIL, trả về xác suất của từng nhãn: {"melanoma": 0.7, ...}"""
    # Dùng nội dung ảnh làm hạt giống để cùng một ảnh luôn cho cùng kết quả.
    rng = random.Random(image.tobytes())
    scores = [rng.random() ** 6 for _ in LABELS]
    return {label: score / sum(scores) for label, score in zip(LABELS, scores)}


def get_advice(label):
    if label in SEE_DOCTOR:
        return "Nên đi khám bác sĩ da liễu sớm để được kiểm tra."
    if label == "invalid":
        return "Hãy chụp lại rõ vùng da cần xem, đủ sáng và không bị mờ."
    return "Nếu vùng da thay đổi hoặc bạn lo lắng, hãy đi khám."
