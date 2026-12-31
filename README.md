# SkinSight

Web hỗ trợ nhận diện bệnh ngoài da từ ảnh. Người dùng tải ảnh lên, xem dấu hiệu gợi ý, theo dõi vết da theo thời gian và xuất phiếu PDF mang đi khám.

> Hệ thống hỗ trợ chẩn đoán, kết quả chỉ mang tính tham khảo và không thay thế chẩn đoán của bác sĩ da liễu.

## Công nghệ

| Phần | Dùng |
|---|---|
| Giao diện | Vue 3, Vite |
| Backend | FastAPI, SQLite |
| Lưu ảnh | Supabase Storage, hoặc thư mục trên máy |
| Model | [DermFM-Zero](https://huggingface.co/redlessone/DermFM-Zero) và lớp phân loại 10 nhãn, chạy bằng ONNX Runtime |

## Cài đặt

Cần Python 3.11 và Node.js 22.12 trở lên. Các lệnh dưới đây chạy trong PowerShell, từ thư mục gốc của project.

```powershell
cd backend
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
cd ..\frontend
npm install
npm run build
```

**Thêm model:** chép `skin_model.onnx` (khoảng 1,2 GB) vào `backend/data/`. File này tạo bằng `training/export_onnx.ipynb`, không có trong git vì nặng và giấy phép của DermFM-Zero không cho phân phối lại. Thiếu file thì web vẫn chạy nhưng kết quả chỉ là **mô phỏng**.

## Chạy

Có hai cách, tùy đang làm gì. Cách nào cũng cần backend, và máy cần trống khoảng 2 GB RAM khi dùng model thật.

**Cách 1. Khi sửa giao diện:** mở hai cửa sổ lệnh, mỗi cửa sổ chạy một phần. Sửa code Vue là thấy ngay.

| Cửa sổ | Lệnh | Cổng |
|---|---|---|
| Backend | `cd backend` rồi `.venv\Scripts\python -m uvicorn main:app` | 8000 |
| Giao diện | `cd frontend` rồi `npm run dev` | 5173 |

Mở http://localhost:5173.

**Cách 2. Khi dùng thật và khi đưa lên mạng:** chỉ chạy backend. FastAPI gửi luôn giao diện đã build trong `frontend/dist`, nên sửa code Vue xong phải chạy lại `npm run build`.

```powershell
cd backend
.venv\Scripts\python -m uvicorn main:app
```

Mở http://localhost:8000.

**Lưu ảnh lên Supabase:** tạo `backend/.env` theo bước 2 của [deploy/README.md](deploy/README.md), rồi thêm `--env-file .env` vào cuối lệnh chạy backend. Sửa `.env` xong phải tắt backend và chạy lại. Không thêm thì ảnh nằm trong `backend/data/images`.

Tạo tài khoản quản trị:

```powershell
cd backend
.venv\Scripts\python create_admin.py ten_dang_nhap
```

Đăng 8 bài kiến thức có sẵn trong [articles/](articles/) (vẫn ở thư mục `backend`). Bài đã có thì được bỏ qua:

```powershell
.venv\Scripts\python add_articles.py
```

Đưa web lên mạng bằng AWS và Cloudflare: [deploy/README.md](deploy/README.md).

## Kiểm thử

```powershell
cd backend
.venv\Scripts\python -m pytest
```

## Notebook

Chạy trên [Google Colab](https://colab.research.google.com): **File → Upload notebook**, chọn file trong thư mục `training/`. Mỗi notebook chạy riêng được, từ ô đầu đến ô cuối.

Giải thích từng notebook, thứ tự chạy và cách thử ảnh của mình: [training/README.md](training/README.md).

**Đã train xong rồi thì chỉ cần mở notebook ứng với việc muốn làm, không phải train lại.**

| Muốn làm gì | Notebook | Loại máy | Hugging Face |
|---|---|---|---|
| Train lại từ đầu | `train_10_labels_v2.0.ipynb` | GPU | Cần |
| Tính lại số liệu, thử ảnh của mình | `evaluate_saved.ipynb` | CPU | Cần từ mục 2 |
| Tạo `skin_model.onnx` cho web, đo tốc độ và RAM | `export_onnx.ipynb` | CPU | Cần |
| Chọn mức cảnh báo ung thư | `choose_warning_level.ipynb` | CPU | Không |
| Vẽ hình cho báo cáo và slide | `report_figures.ipynb` | CPU | Không |

Nếu làm lại từ đầu thì chạy theo đúng thứ tự trong bảng. `report_figures.ipynb` cần thư mục `demo` do `export_onnx.ipynb` tạo.

### Chuẩn bị

1. **Google Drive:** các notebook đọc và ghi trong `MyDrive/skin_cancer_train`. Dùng đúng tài khoản Google đã train, vì kết quả nằm ở đó.
2. **Hugging Face:** đăng nhập, nhận điều khoản ở [Derm Foundation](https://huggingface.co/google/derm-foundation) và [DermFM-Zero](https://huggingface.co/redlessone/DermFM-Zero), rồi tạo token loại *Read*. Lưu token trong mục Secrets của Colab (biểu tượng chìa khóa) với tên `HF_TOKEN`. Không dán token vào ô code.

### File phải giữ trên Drive

Mất các file này thì phải train lại. Chúng không có trong git.

| File trong `skin_cancer_train/full` | Là gì |
|---|---|
| `image_list.csv` | Danh sách ảnh và cách chia train, val, test |
| `features_derm.npz`, `features_dermfm.npz` | Vector đặc trưng của từng ảnh |
| `head_Derm_Foundation.npz`, `head_DermFM-Zero.npz` | Lớp phân loại đã train |
| `cnn_scratch.keras` | CNN train từ đầu |
| `skin_model.onnx` | Model cho web |
| `results_*.csv` | Bảng số liệu |

### Đổi tài khoản Google Drive

Kết quả train nằm ở Drive của tài khoản cũ. Chuyển sang tài khoản mới như sau:

1. Ở tài khoản **cũ**: chuột phải vào thư mục `skin_cancer_train`, chọn Chia sẻ, thêm email của tài khoản mới.
2. Ở tài khoản **mới**: mở mục Được chia sẻ với tôi, thêm lối tắt của thư mục đó vào Drive của tôi, rồi đổi tên lối tắt thành `skin_cancer_old`.
3. Mở Colab bằng tài khoản mới và chạy ô dưới đây để chép về Drive mới, khoảng 1,5 GB:

```python
from google.colab import drive
drive.mount('/content/drive')
!cp -rL /content/drive/MyDrive/skin_cancer_old /content/drive/MyDrive/skin_cancer_train
!ls -lh /content/drive/MyDrive/skin_cancer_train/full
drive.flush_and_unmount()
```

Secrets của Colab đi theo tài khoản Google, nên phải thêm lại `HF_TOKEN` ở tài khoản mới. Tài khoản Hugging Face vẫn dùng như cũ.

### Khi gặp lỗi

- **`NameError: name '...' is not defined`:** phiên Colab đã khởi động lại hoặc bỏ sót ô phía trên. Chạy lại từ ô đầu.
- **Lỗi khi cài hoặc import `open_clip`:** Colab hoặc mã của DermFM-Zero đã đổi phiên bản. Lần chạy thành công (tháng 12/2026) dùng Python 3.13, TensorFlow 2.22.0, Keras 3.15.1, PyTorch 2.14.1 và DermFM-Zero ở commit `c9f3d6a`.

## Giấy phép

Code dùng giấy phép Apache 2.0, xem [LICENSE](LICENSE). Model và các bộ ảnh có giấy phép riêng, trong đó DermFM-Zero, ISIC 2019 và MILK10k chỉ được dùng phi thương mại.
