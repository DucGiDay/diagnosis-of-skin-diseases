# Hướng dẫn chạy notebook

Có 5 notebook, chạy trên [Google Colab](https://colab.research.google.com). Cách chuẩn bị Drive, token Hugging Face và cách sửa lỗi nằm ở mục Notebook của [README chính](../README.md#notebook).

> Hệ thống hỗ trợ chẩn đoán, kết quả chỉ mang tính tham khảo và không thay thế chẩn đoán của bác sĩ da liễu.

## Thứ tự chạy

**Đã train xong thì không chạy lại số 1.** Chỉ mở notebook ứng với việc cần làm.

| Thứ tự | Notebook | Máy | Phải có trước |
|---|---|---|---|
| 1 | `train_10_labels_v2.0.ipynb` | GPU | Không cần gì |
| 2 | `evaluate_saved.ipynb` | CPU | Kết quả của số 1 |
| 3 | `export_onnx.ipynb` | CPU | Kết quả của số 1 |
| 4 | `choose_warning_level.ipynb` | CPU | Kết quả của số 1 |
| 5 | `report_figures.ipynb` | CPU | Kết quả của số 1 và ảnh demo của số 3 |

Số 2, 3, 4 không phụ thuộc nhau, chạy cái nào trước cũng được.

## Từng notebook làm gì

### 1. `train_10_labels_v2.0.ipynb`: tạo ra model

- Tải ảnh, gắn 10 nhãn, chia thành ba tập train, val và test.
- Train CNN từ đầu. Với Derm Foundation và DermFM-Zero thì giữ nguyên model có sẵn, chỉ train thêm lớp phân loại cuối.
- So ba model và lưu kết quả lên Drive.
- Đây là file duy nhất cần GPU và chạy lâu. Chạy lại với `QUICK_TEST = False` sẽ ghi đè kết quả cũ trong thư mục `full`.

### 2. `evaluate_saved.ipynb`: chấm điểm lại mà không cần train

- Tính lại độ chính xác từ file đã lưu.
- Kiểm tra điểm có bị cao ảo không, bằng cách chỉ chấm trên ảnh DermFM-Zero chưa từng thấy.
- Đo riêng trên ảnh chụp thường, và cho tải ảnh của mình lên thử.
- Dùng khi hội đồng hỏi "số này ở đâu ra?".

### 3. `export_onnx.ipynb`: đóng gói model cho web

- Gộp DermFM-Zero và lớp phân loại thành một file `skin_model.onnx` để backend dùng.
- Kiểm tra file mới cho kết quả giống bản gốc, rồi đo tốc độ và RAM. Số đo dùng cho slide "Vì sao dùng ONNX".
- Tải sẵn ảnh demo để trình bày.

### 4. `choose_warning_level.ipynb`: chọn lúc nào web phải cảnh báo ung thư

- Ví dụ model đoán "nốt ruồi" nhưng vẫn thấy 25% khả năng ung thư thì có nên nhắc đi khám không?
- Thử các mức từ 5% đến 50%, rồi chọn mức cao nhất vẫn cảnh báo được ít nhất 95% ảnh ung thư trên tập val.
- Kết quả đã chọn là **15%**, đặt ở `CANCER_WARNING_LEVEL` trong [backend/model.py](../backend/model.py).

### 5. `report_figures.ipynb`: vẽ hình cho báo cáo và slide

- `compare_models.png`: biểu đồ so ba model trên cả tập test.
- `compare_on_images.png`: ba model cùng đoán trên một số ảnh, để minh họa.

## Thử một ảnh của mình

Cách nhẹ nhất là dùng `skin_model.onnx`, đúng model mà web đang dùng. Không cần GPU, không cần Hugging Face, không train lại.

1. Tạo notebook mới trên Colab, dán ô dưới đây rồi chạy.
2. Đồng ý cho kết nối Drive, bấm **Choose Files** và chọn ảnh.
3. Muốn thử ảnh khác thì chạy lại ô.

```python
!pip install -q onnxruntime
import numpy as np, onnxruntime
from PIL import Image, ImageOps
from google.colab import drive, files
drive.mount('/content/drive')

FULL = '/content/drive/MyDrive/skin_cancer_train/full'
labels = np.load(FULL + '/head_DermFM-Zero.npz')['labels']
session = onnxruntime.InferenceSession(FULL + '/skin_model.onnx')

def prepare(image):
    # Thu cạnh ngắn về 224 rồi cắt ô vuông ở giữa, giống lúc train
    image = ImageOps.exif_transpose(image).convert('RGB')
    scale = 224 / min(image.size)
    w, h = [max(224, int(side * scale)) for side in image.size]
    left, top = round((w - 224) / 2), round((h - 224) / 2)
    image = image.resize((w, h), Image.BICUBIC).crop((left, top, left + 224, top + 224))
    return (np.asarray(image, np.float32) / 255).transpose(2, 0, 1)[None]

for name in files.upload():
    probs = session.run(None, {'image': prepare(Image.open(name))})[0][0]
    print(name)
    for k in probs.argsort()[::-1][:3]:
        print(f'  {labels[k]}: {probs[k]:.1%}')
```

Model chỉ nhìn ô vuông ở giữa ảnh, nên chụp sao cho vết da nằm giữa, đủ sáng và rõ nét. Dùng ảnh JPG, PNG hoặc WEBP; ảnh HEIC của iPhone phải đổi sang JPG trước.

Muốn so cả Derm Foundation và DermFM-Zero trên cùng ảnh thì dùng mục 3 của `evaluate_saved.ipynb`: chạy ô kết nối Drive ở mục 1, ô đăng nhập ở mục 2, rồi các ô của mục 3. Cách này nặng RAM hơn nhiều vì phải nạp cả hai model nền.
