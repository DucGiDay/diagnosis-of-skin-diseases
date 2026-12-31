# Kết quả khảo sát: web hỗ trợ nhận diện bệnh ngoài da

Ngày tổng hợp: 30/12/2026

Dự án có tên mới là **SkinSight**, không còn dùng tên "Doctor V". Giao diện bắt buộc đổi, không dùng React nữa. MongoDB không còn là bắt buộc.

> **Nguyên tắc bắt buộc:** đây là sản phẩm **hỗ trợ chẩn đoán**, không tự đưa ra chẩn đoán và không thay thế bác sĩ. Báo cáo và giao diện đều phải nhấn mạnh điều này (mục 8).

## 1. Kết luận chính

1. **Hướng làm:** so sánh ba model trên cùng dữ liệu và cùng tập test, rồi lấy model tốt hơn trong hai model nền.
   - Mốc so sánh: CNN train từ đầu, kiến trúc lấy từ bài hướng dẫn của TensorFlow (mục 7). Các bảng bên dưới còn gọi là "CNN tự xây", báo cáo và slide **không dùng tên này**.
   - Ứng viên 1: Derm Foundation (Google) + tự train lớp phân loại cuối.
   - Ứng viên 2: DermFM-Zero + tự train lớp phân loại cuối.
2. **Câu chuyện để bảo vệ:** CNN tự xây còn yếu → áp dụng transfer learning → so sánh kết quả.
3. **10 nhãn:** 8 nhóm tổn thương da, "Khỏe mạnh" và "Ảnh không phù hợp".
4. **Báo cáo phải sửa một số lỗi nặng dù chọn model nào**, nhất là phần sót của đề tài "văn bản hành chính" và việc chưa có số liệu (mục 7).
5. **Đã train xong, chọn DermFM-Zero.** Balanced accuracy trên tập test là 0,771, cao hơn Derm Foundation (0,678) và CNN tự xây (0,517). Số liệu ở mục 6.
6. **Web làm bản gọn:** đăng nhập, dự đoán, lịch sử, cộng 3 chức năng mới là theo dõi vết da, phiếu PDF và trang quản trị (mục 9).

## 2. Hiện trạng sản phẩm

Mục này mô tả code cũ. Phạm vi web mới nằm ở mục 9.

### Công nghệ

| Phần | Đang dùng |
|---|---|
| Giao diện (`sc-fe`) | React 18, TypeScript, Vite, Ant Design, Redux, cổng 5173 |
| Backend (`sc-be`) | Flask, JWT, bcrypt, TensorFlow 2.14 / Keras, cổng 5000 |
| Dữ liệu | MongoDB (`skin_cancer`), ảnh bài viết trên AWS S3 |
| Model | `modelVip.h5`: CNN 3 lớp tích chập, khoảng 4 triệu tham số, ảnh 180×180, 9 bệnh + "error" |

### Luồng nghiệp vụ

1. **Đăng ký**, rồi **đăng nhập** bằng username.
2. **Predict:** chọn ảnh, bấm Predict. Màn hình hiện tên bệnh, độ tin cậy và xác suất từng bệnh. Ảnh không phù hợp thì có thông báo riêng.
3. **Lưu tự động** mỗi lần Predict vào lịch sử, kể cả ảnh không phù hợp.
4. **History:** xem, lọc theo bệnh, xem chi tiết, xóa.
5. **Dashboard:** đăng bài kèm ảnh, like, bình luận, trả lời. API sửa và xóa bài đã có nhưng giao diện chưa có nút.

Code chỉ có một loại người dùng, không có vai trò admin hay bác sĩ.

### Luồng code của một lần chẩn đoán

| Bước | Giao diện | Backend | Dữ liệu |
|---|---|---|---|
| Đăng nhập | `components/auth/Login.tsx` | `POST /api/login`, cấp JWT 1 ngày | Đọc `User` |
| Dự đoán | `components/predict/index.tsx` | `POST /api/predict`, chạy `modelVip.h5` | Không ghi DB |
| Lưu | `components/predict/index.tsx`, đổi ảnh sang base64 | `POST /api/store` | Ghi `Predict` |
| Xem lại | `components/history`, `components/getDetail` | API danh sách, chi tiết, xóa | Đọc, xóa `Predict` |

### MongoDB lưu gì

| Collection | Nội dung |
|---|---|
| `User` | Mã người dùng, username, email, mật khẩu đã băm |
| `Predict` | Người dùng, ảnh dạng base64, tên bệnh, độ tin cậy, xác suất từng nhãn, thời gian |
| `Post` | Bài viết, link ảnh, bình luận, trả lời, lượt thích |
| `metadata` | Số đếm để sinh ID |

Backend không fix cứng tài khoản nào. Lúc kiểm tra, MongoDB chưa chạy trên máy nên đăng ký, đăng nhập, lịch sử và bài viết đều chưa dùng được. Khi MongoDB chạy, chỉ cần đăng ký một tài khoản mới.

### Vấn đề trong code

| Mức | Vấn đề | Vị trí |
|---|---|---|
| Nặng | "Benign Moles" là **số ngẫu nhiên**, cùng một ảnh cho kết quả khác nhau mỗi lần | `sc-be/api/App.py:164` |
| Nặng | `/api/store` không cần đăng nhập và tin `userId` gửi lên | `sc-be/api/App.py:180` |
| Nặng | API tìm theo bệnh trả về kết quả và ảnh của mọi người dùng | `sc-be/api/App.py:274` |
| Nặng | Khóa ký token mặc định là `fallback-secret-key` nếu không đặt `SECRET_KEY` | `sc-be/api/App.py:29` |
| Vừa | Mỗi lần dự đoán lại nạp model và chạy dự đoán 3 lần, gây chậm | `sc-be/api/App.py:134` |
| Vừa | Dự đoán và lưu là hai lần gọi riêng; lưu lỗi thì người dùng không biết | `predict/index.tsx` |
| Nhẹ | Sai mật khẩu không báo lỗi; bộ lọc bệnh lệch chữ hoa với tên nhiều từ | Giao diện |

### Model hiện tại

- Thử 11 ảnh: ảnh laptop được nhận đúng là không phù hợp, còn 3/10 ảnh bệnh khác với tên bệnh trong tên file. Ví dụ, một nốt ruồi bẩm sinh bị báo melanoma 0,99.
- Mẫu này quá nhỏ để kết luận độ chính xác. Notebook train cũ cũng không lưu kết quả nào.

## 3. So sánh model

### Tổng quan 3 hướng

| | CNN tự xây (train lại) | Derm Foundation (Google) | DermFM-Zero |
|---|---|---|---|
| Vai trò | Mốc so sánh | Ứng viên 1 | Ứng viên 2 |
| TensorFlow/Keras/CNN | Đúng cả 3 | Đúng cả 3 (nền là ResNet, một loại CNN) | Không: PyTorch + Vision Transformer |
| Độ chính xác (kỳ vọng, chưa đo) | Yếu nhất | Hơn CNN tự xây rõ rệt | Hơn CNN tự xây rõ rệt |
| Phải train | Cả model, với 10 nhãn | Chỉ lớp cuối | Chỉ lớp cuối |
| Sửa báo cáo | Ít, nhưng vẫn phải thêm số liệu | Vừa: thêm transfer learning và kết quả | Nhiều nhất: thêm cả PyTorch, Transformer |
| Ghép vào backend | Dễ nhất: dùng TensorFlow, model nhẹ | Vừa: vẫn dùng TensorFlow, model khoảng 1,5 GB | Khó hơn: phải cài thêm PyTorch, model khoảng 1,7 GB |

File model cũ `modelVip.h5` từng lệch 3/10 ảnh bệnh so với tên file (mục 2). Mẫu này quá nhỏ và bộ nhãn cũng khác, nên không dùng làm số liệu cho cột CNN tự xây.

### Hai ứng viên chính

| | Derm Foundation | DermFM-Zero |
|---|---|---|
| Bản chất | CNN (BiT ResNet101x3), ảnh 448×448, vector 6.144 chiều | Vision Transformer, học từ ảnh và văn bản |
| Công nghệ | TensorFlow, cùng họ với backend | PyTorch, phải cài thêm vào backend |
| Hợp với "TensorFlow, Keras và CNN" | Có | Không |
| Bằng chứng | Benchmark độc lập 12.345 ảnh soi da, 40 loại tổn thương: weighted F1 69,5 | Tác giả tự báo cáo: 86,3% trên HAM10000 khi train lớp cuối với 10% dữ liệu |
| Ảnh đã dùng để pretrain | Không công bố danh sách, có một bộ ảnh ung thư da từ Úc | Có danh sách ảnh ISIC, đối chiếu được |
| Giấy phép | Điều khoản riêng của Google | Chỉ nghiên cứu học thuật phi thương mại |
| Lưu ý | Google đã xếp vào diện cũ, khuyên dùng MedSigLIP cho dự án mới | Phải dùng bản `open_clip` riêng của tác giả |
| Sửa báo cáo | Vừa | Nhiều hơn |

Hai con số trên đo ở hai bộ ảnh khác nhau nên **không so trực tiếp được**. Đó là lý do phải tự chạy cả hai.

### Các model đã xem nhưng không chọn

| Model | Lý do |
|---|---|
| `Jayanth2002/dinov2-base-finetuned-SkinDisease` | 95,6% là số tự báo cáo, bài báo không nói rõ cách chia tập, không có nhãn "ảnh không phù hợp" |
| MedSigLIP | Kết quả tốt (69,8 trong cùng benchmark) nhưng cần PyTorch và chỉ nhỉnh hơn Derm Foundation rất ít |
| Giải nhất SIIM-ISIC 2020 | AUC 0,949 là điểm của cả bộ 18 model, train nặng |
| EfficientNet-B0 (7 nhóm bệnh) | Nhẹ, balanced accuracy 79,6%, chưa kiểm chứng bên ngoài |

### Cách chọn model cuối

- So balanced accuracy trên tập **validation**, không chọn theo tập test.
- Nếu chênh lệch chưa rõ (khoảng tin cậy 95% chứa 0) thì chọn **Derm Foundation**, vì nó là CNN chạy bằng TensorFlow, hợp với chương 2 và ít phải sửa báo cáo.
- **Chưa chốt:** có thêm EfficientNet-B0 (CNN nhẹ, có sẵn trong Keras) làm model dự phòng cho máy yếu hay không. Notebook hiện chưa có model này.

## 4. Bộ nhãn

| Nhãn | Tiếng Việt |
|---|---|
| melanoma | Ung thư hắc tố |
| basal cell carcinoma | Ung thư biểu mô tế bào đáy |
| squamous cell carcinoma | Ung thư biểu mô tế bào vảy |
| actinic keratosis | Dày sừng quang hóa |
| nevus | Nốt ruồi |
| benign keratosis | Dày sừng lành tính |
| dermatofibroma | U xơ da |
| vascular lesion | Tổn thương mạch máu |
| healthy | Khỏe mạnh |
| invalid | Ảnh không phù hợp |

- Seborrheic keratosis và pigmented benign keratosis được gộp thành "dày sừng lành tính", vì ISIC 2019 gộp sẵn và cả hai đều lành tính. Vì vậy 9 bệnh cũ còn 8 nhóm.
- Bộ nhãn này là **tổn thương da liên quan tới ung thư**, không gồm mụn, chàm hay vảy nến. Thêm các bệnh đó cần bộ ảnh khác.
- Trên app nên ghi "Không thấy dấu hiệu bất thường" thay cho khẳng định "Khỏe mạnh".

## 5. Dataset

### Dùng để train

| Dataset | Dùng cho | Quy mô | Giấy phép |
|---|---|---|---|
| [ISIC 2019](https://challenge.isic-archive.com/data/) | 8 nhóm bệnh | 25.331 ảnh | Phi thương mại |
| [MILK10k](https://challenge.isic-archive.com/data/) | 8 nhóm bệnh, vùng da lành | 5.240 tổn thương, mỗi cái có ảnh chụp thường và ảnh soi da | Phi thương mại |
| [MCSI](https://zenodo.org/records/8360076) | Khỏe mạnh | 100 ảnh da bình thường | CC BY 4.0 |
| [11k Hands](https://huggingface.co/datasets/ryushinn/11k-Hands) | Khỏe mạnh | 11.076 ảnh bàn tay | MIT (theo trang Hugging Face) |
| [COCO val2017](https://cocodataset.org) | Ảnh không phù hợp | 5.000 ảnh đời thường | Xem điều khoản COCO |

Kế hoạch lấy tối đa 1.000 ảnh mỗi nhãn. Dermatofibroma và tổn thương mạch máu chỉ có khoảng 340 ảnh mỗi nhóm.

Số ảnh từng bệnh trong ISIC 2019:

| Nevus | Melanoma | BCC | Dày sừng lành tính | AK | SCC | Mạch máu | Dermatofibroma |
|---|---|---|---|---|---|---|---|
| 12.875 | 4.522 | 3.323 | 2.624 | 867 | 628 | 253 | 239 |

### Có thể dùng để kiểm tra thêm

- [DERM12345](https://huggingface.co/datasets/DermaVLM/derm12345): 12.345 ảnh soi da, có mã bệnh nhân, CC BY 4.0.
- [PAD-UFES-20](https://data.mendeley.com/datasets/zr7vgbcyr2/1): 2.298 ảnh điện thoại, 6 bệnh, CC BY 4.0.

### Đã xem và loại

- `MegPaulson/Healthy_Skin`: lẫn nốt đen giống melanoma, vết loét, ve.
- `sillamainproject/Normal_Skin`: lẫn ảnh nhiễu.
- `ahmed-ai/skin-lesions-classification-dataset`: chưa xem được ảnh lớp "Healthy" nên không dùng.

### Rủi ro của dữ liệu

- **"Khỏe mạnh" là nhãn khó nhất.** Vùng da lành cắt từ MILK10k hay dính mép tổn thương, vảy hoặc mực đánh dấu. Notebook chỉ giữ 1/3 ảnh sạch nhất, nhưng vẫn cần xem lại bằng mắt.
- **Phải chia tập theo tổn thương.** ISIC 2019 có nhiều ảnh của cùng một tổn thương; chia ngẫu nhiên sẽ cho điểm cao ảo.
- **Model có thể học mẹo từ nền ảnh**, ví dụ nền trắng của 11k Hands. Vì vậy cần xem kết quả theo từng nguồn ảnh.

## 6. Kế hoạch thực nghiệm

Notebook: [`training/train_10_labels_v2.0.ipynb`](training/train_10_labels_v2.0.ipynb), chạy trên Google Colab vì máy không có GPU NVIDIA.

**Trạng thái: đã chạy chính thức trên Colab** (`QUICK_TEST = False`). File kết quả nằm trên Google Drive, thư mục `skin_cancer_train/full`.

### Các bước

1. Nhận điều khoản trên Hugging Face ở [Derm Foundation](https://huggingface.co/google/derm-foundation) và [DermFM-Zero](https://huggingface.co/redlessone/DermFM-Zero), tạo token loại Read.
2. Mở notebook trên Colab, bật GPU, chạy với `QUICK_TEST = True` để tìm lỗi. Số liệu lần này không dùng cho báo cáo.
3. Xem lại ảnh nhãn "healthy", bỏ ảnh dính tổn thương.
4. Đổi `QUICK_TEST = False`, chạy lại từ ô cấu hình.
5. Lấy bảng kết quả và hình trong Google Drive để đưa vào báo cáo.
6. Đo thời gian xử lý một ảnh khi chỉ có CPU, để chọn máy chạy demo (mục 9).
7. Ghép model được chọn vào API dự đoán của backend mới.

### Số liệu cần có trong báo cáo

| Chỉ số | Vì sao cần |
|---|---|
| Balanced accuracy, macro F1 | Công bằng khi số ảnh giữa các nhãn lệch nhau |
| Tỷ lệ phát hiện melanoma | Bỏ sót melanoma là lỗi nguy hiểm |
| Số ca ung thư bị báo "healthy" hoặc "invalid" | Lỗi nguy hiểm nhất của hai nhãn mới |
| Ma trận nhầm lẫn | Cho thấy bệnh nào hay bị nhầm |
| Kết quả theo loại ảnh | Ảnh điện thoại thường khó hơn ảnh soi da |

Kết quả trên tập test (1.747 ảnh, 10 nhãn):

| Model | Accuracy | Balanced accuracy (khoảng tin cậy 95%) | Macro F1 | Phát hiện melanoma | Ung thư bị báo healthy/invalid |
|---|---|---|---|---|---|
| CNN tự xây | 0,504 | 0,517 (0,491 - 0,543) | 0,495 | 0,330 | 14/602 |
| Derm Foundation + lớp phân loại | 0,653 | 0,678 (0,653 - 0,702) | 0,666 | 0,498 | 0/602 |
| DermFM-Zero + lớp phân loại | 0,752 | 0,771 (0,747 - 0,793) | 0,769 | 0,693 | 1/602 |

### Model được chọn: DermFM-Zero

Balanced accuracy của hai ứng viên:

| Tập ảnh | Số ảnh | Derm Foundation | DermFM-Zero | Chênh lệch, khoảng tin cậy 95% |
|---|---|---|---|---|
| Validation (dùng để chọn) | 1.715 | 0,675 | 0,791 | +0,090 đến +0,143 |
| Test | 1.747 | 0,678 | 0,771 | +0,067 đến +0,119 |
| Test, chỉ ảnh DermFM-Zero chưa thấy khi pretrain | 1.498 | 0,680 | 0,750 | +0,043 đến +0,097 |

- Chọn trên validation theo quy tắc ở mục 3. Khoảng tin cậy không chứa 0 nên chênh lệch rõ ràng.
- DermFM-Zero đã thấy 249/1.747 ảnh test khi pretrain. Bỏ các ảnh này thì điểm giảm còn 0,750 nhưng vẫn cao hơn Derm Foundation. Báo cáo nên ghi cả hai số.
- Trên ảnh chưa thấy, DermFM-Zero nhận ra 65,2% ảnh melanoma, tức là vẫn bỏ sót khoảng 1/3. Đây là hạn chế phải ghi rõ.
- Ở Bệnh viện Da liễu Trung ương, khoảng 90% trong hơn 100 ca ung thư hắc tố giai đoạn 2020–2026 nằm ở bàn chân và móng chân ([Tuổi Trẻ](https://tuoitre.vn/dau-hieu-mac-ung-thu-tu-vet-den-o-ban-tay-mong-chan-100261221123440314.htm)). Chưa kiểm tra bộ dữ liệu có bao nhiêu ảnh ở vùng này, nên chưa nói được model nhận tốt ở đó hay không. Nên đưa vào phần hạn chế của báo cáo và slide.
- Derm Foundation không công bố danh sách ảnh pretrain nên không kiểm tra được theo cách này.

### Kết quả theo loại ảnh

Tỷ lệ đúng trên tập test, lấy từ `results_by_source.csv`:

| Loại ảnh | Số ảnh | CNN | Derm Foundation | DermFM-Zero |
|---|---|---|---|---|
| **Ảnh chụp thường** (`milk_clinical`) | 431 | 0,371 | 0,508 | **0,582** |
| Ảnh soi da MILK10k | 431 | 0,390 | 0,545 | 0,671 |
| Ảnh soi da ISIC 2019 | 479 | 0,374 | 0,597 | 0,770 |
| Da khỏe mạnh (3 nguồn) | 208 | 0,870 | 0,971 | 0,990 |
| Ảnh không phù hợp | 198 | 0,975 | 1,000 | 1,000 |

- **Người dùng web chụp bằng điện thoại, nên con số sát thực tế nhất là 58%, không phải 77%.** Con số 77% cao hơn một phần nhờ hai nhãn dễ là "healthy" và "invalid". Báo cáo và slide phải nói cả hai số.
- Trên 24 ảnh demo, DermFM-Zero đúng 13, Derm Foundation 16, CNN 14. Mẫu này quá nhỏ, bảng dưới đo trên toàn bộ ảnh.

So hai ứng viên theo từng loại ảnh, **chỉ tính ảnh DermFM-Zero chưa thấy khi pretrain**, đo bằng mục 2 của [`training/evaluate_saved.ipynb`](training/evaluate_saved.ipynb):

| Loại ảnh | Số ảnh | Balanced accuracy, Derm Foundation | Balanced accuracy, DermFM-Zero | Chênh lệch, khoảng tin cậy 95% | Phát hiện melanoma (Derm / DermFM) |
|---|---|---|---|---|---|
| **Ảnh chụp thường** | 431 | 0,517 | **0,646** | +0,060 đến +0,204 | 0,600 / 0,600 |
| Ảnh soi da MILK10k | 431 | 0,554 | 0,714 | +0,093 đến +0,231 | 0,427 / 0,733 |
| Ảnh soi da ISIC 2019 | 230 | 0,642 | 0,725 | +0,022 đến +0,145 | 0,321 / 0,571 |

- **DermFM-Zero hơn rõ ràng ở cả ba loại ảnh**, kể cả ảnh chụp thường. Không khoảng tin cậy nào chứa 0.
- DermFM-Zero chưa thấy ảnh chụp thường nào trong tập test khi pretrain, nên con số 58% không bị cao ảo. Cả 249 ảnh đã thấy đều thuộc ISIC 2019.
- Riêng melanoma trên ảnh chụp thường thì hai model ngang nhau, đều nhận ra 60%.
- Không chọn lại model theo tập test, vì quy tắc chọn đã đặt trước trên tập val.

### Mức cảnh báo ung thư: 15%

Web cảnh báo khi model đoán một nhãn ung thư, hoặc khi tổng xác suất của ba nhãn ung thư từ 15% trở lên. Mức này chọn trên tập val theo quy tắc đặt trước: mức cao nhất vẫn cảnh báo được ít nhất 95% ảnh ung thư (15% đạt 95,9%, 20% chỉ đạt 94,8%).

Kết quả trên tập test:

| | Chỉ dựa vào nhãn cao nhất | Có mức cảnh báo 15% |
|---|---|---|
| Ảnh ung thư được cảnh báo (602 ảnh) | 77,4% | **96,3%** |
| Riêng melanoma (215 ảnh) | 71,6% | **93,5%** |
| Báo nhầm ở ảnh bệnh không phải ung thư (739 ảnh) | 22,6% | 51,3% |
| Báo nhầm ở ảnh da khỏe và ảnh không phù hợp (406 ảnh) | 0,2% | 1,0% |

- Số ảnh ung thư không được cảnh báo giảm từ khoảng 136 xuống khoảng 22 trên 602 ảnh.
- **Cái giá:** khoảng một nửa ảnh bệnh không phải ung thư bị báo nhầm. Nhóm này gồm cả dày sừng quang hóa, vốn cũng nên đi khám. Chấp nhận được vì cảnh báo chỉ nhắc đi khám, còn bỏ sót ung thư nguy hiểm hơn.
- Model **không** chính xác hơn. Chỉ có cách dùng kết quả của model là an toàn hơn.

Riêng **ảnh chụp thường** trong tập test (431 ảnh, gần với ảnh người dùng web nhất):

| | Chỉ dựa vào nhãn cao nhất | Có mức cảnh báo 15% |
|---|---|---|
| Ảnh ung thư được cảnh báo (216 ảnh) | 74,1% | **96,8%** |
| Riêng melanoma (75 ảnh) | 61,3% | **93,3%** |
| Báo nhầm ở ảnh bệnh không phải ung thư (215 ảnh) | 34,0% | 68,8% |

- Khả năng cảnh báo giữ được trên ảnh chụp thường, nhưng báo nhầm nhiều hơn: hơn 2/3 ảnh bệnh không phải ung thư.
- Trang Giới thiệu dùng số của ảnh chụp thường, vì sát với người dùng hơn.

### Đưa vào báo cáo và slide

Mỗi lần thêm code thì bổ sung bảng này. Hình 1 và 2 tạo bằng [`training/report_figures.ipynb`](training/report_figures.ipynb).

| Nội dung | Báo cáo | Slide |
|---|---|---|
| Hình 1: so sánh 3 model trên tập test (`compare_models.png`) | Có | Có, slide chính của phần kết quả |
| Hình 2: ba model trên cùng một ảnh (`compare_on_images.png`) | Có | Có, để minh họa |
| Bảng đủ chỉ số của 3 model | Có | Không, để ở slide dự phòng |
| Kết quả theo loại ảnh, nhất là ảnh chụp thường 58% | Có | Có, cùng slide giới hạn |
| Ma trận nhầm lẫn | Cả 3 model | Chỉ DermFM-Zero |
| Biểu đồ quá trình train (`history_*.png`) | Có | Không |
| Quy tắc chọn model, kiểm tra ảnh đã thấy khi pretrain | Có | Một câu, chi tiết để ở slide dự phòng |
| Bảng tự làm, tham khảo, AI trợ giúp (mục 7) | Không, chỉ trích nguồn trong tài liệu tham khảo | Không, để ở ghi chú khi nói |
| Vấn đề đã giải quyết (mục 7) | Có, phần chính | Có, phần chính |
| Sơ đồ ảnh → model nền → lớp phân loại → xác suất 10 nhãn | Có | Có |
| Vì sao dùng ONNX, kèm thời gian xử lý và RAM đo bằng [`training/export_onnx.ipynb`](training/export_onnx.ipynb) | Có, phần triển khai | Có, một slide riêng |
| Mức cảnh báo ung thư, đo bằng [`training/choose_warning_level.ipynb`](training/choose_warning_level.ipynb) | Có, bảng có và không có cảnh báo trên tập test | Có, một câu: trên ảnh chụp thường cảnh báo được 97% ảnh ung thư, đổi lại báo nhầm hơn 2/3 ảnh bệnh khác |
| Code xuất ONNX, code vẽ hình | Không, chỉ nhắc tên file | Không |
| Giới hạn: bỏ sót khoảng 1/3 ảnh melanoma, chỉ hỗ trợ chẩn đoán | Có | Có |

**Ý chính của slide "Vì sao dùng ONNX":**

1. Vấn đề: máy chủ không có GPU. Chạy DermFM-Zero bằng PyTorch tốn 3,58 GB RAM, phải cài PyTorch và mã riêng của tác giả.
2. Cách làm: chỉ giữ phần xử lý ảnh, gộp với lớp phân loại đã train, xuất thành một file ONNX. Không train lại.
3. Kết quả: RAM còn 1,57 GB, giảm hơn một nửa. Kết quả trên 5 ảnh demo không đổi. Web chỉ cần cài `onnxruntime`.

RAM giảm chủ yếu vì bỏ phần đọc văn bản và các bản sao lúc nạp, không phải vì ONNX nén model. ONNX cũng không làm model chính xác hơn, và tốc độ gần như không đổi (2,40 so với 2,46 giây một ảnh). **Không dùng số 9,3 GB đã đo trước đó**, vì lần đó tính lẫn cả TensorFlow.

## 7. Báo cáo cần sửa

Đã đọc phần chữ của `Hoang_Trung_Duc_DATN.docx`, chưa xem được các hình.

### Phải sửa dù chọn model nào

1. **Sót nội dung đề tài khác.** "Văn bản hành chính" có ở mục 1.2.1, 1.2.3, tổng kết chương 3 và kết luận. Kết luận còn nhắc BERT và ElasticSearch. Hai bảng ở chương 3 ghi "Sửa văn bản", "Xóa văn bản".
2. **Không có số liệu.** Báo cáo ghi "độ chính xác cao" nhưng không có accuracy hay ma trận nhầm lẫn.
3. **Có chức năng mà code không có.** Báo cáo mô tả vai trò Admin, quản lý, sửa và xóa người dùng, nhưng backend không có vai trò admin hay API nào cho việc này. Web mới sẽ có trang quản trị, nên sửa phần mô tả cho khớp phạm vi ở mục 9.
4. **Sai công nghệ.** Báo cáo viết FastAPI, code dùng Flask; nếu backend mới dùng FastAPI thì giữ được phần này. Báo cáo hướng dẫn Create React App, còn giao diện mới không dùng React, nên phải viết lại phần React theo công nghệ được chọn.
5. **Ghi thứ không có trong project.** Model không có Batch Normalization, và project không có file Docker.
6. **Thiếu cơ sở dữ liệu** trong phần công nghệ. Ghi theo loại dùng thật: SQLite nếu theo mục 9.
7. **Khảo sát thiếu căn cứ.** Báo cáo ghi "đa số", "phần lớn" nhưng không có số người hay cách khảo sát. Nếu không khảo sát thật thì đổi thành phân tích nhu cầu.
8. **Lỗi trình bày.** Phần FastAPI và lời cảm ơn bị lặp, số mục và số bảng lệch, tên đề tài ở lời mở đầu khác trang bìa. "Chuẩn đoán" phải là "chẩn đoán"; nếu tên đề tài đã đăng ký như vậy thì hỏi khoa trước khi đổi.
9. **Chức năng đã bỏ.** Nếu báo cáo có phần đăng bài, like, bình luận hoặc AWS S3 thì bỏ, và thêm 3 chức năng mới ở mục 9.

### Sửa theo model được chọn

| Phần | Derm Foundation | DermFM-Zero |
|---|---|---|
| Tên chương 2 | Giữ nguyên | Phải đổi |
| Lý thuyết CNN, Keras | Giữ, thêm transfer learning và ResNet | Giữ cho model mốc, thêm PyTorch và Vision Transformer |
| Dữ liệu và cách train | Viết lại | Viết lại |
| Kết quả thực nghiệm | Viết mới | Viết mới |
| "9 loại bệnh" | Đổi thành 8 nhóm + 2 nhãn | Đổi thành 8 nhóm + 2 nhãn |
| Kết luận, tài liệu tham khảo | Cập nhật, thêm nguồn model và dataset | Cập nhật, thêm nguồn model và dataset |

### Dùng model có sẵn có ổn không?

Ổn, nếu ghi rõ nguồn. Nên hỏi giảng viên hướng dẫn trước khi viết lại chương 2.

### Phần tự làm, phần tham khảo, phần AI trợ giúp

Giám thị yêu cầu báo cáo tập trung vào **vấn đề đã giải quyết**, và nói rõ phần nào tự làm, phần nào tham khảo, phần nào AI trợ giúp. Không trung thực thì không đạt.

Sinh viên đã chốt (31/12/2026): bảng này **không đưa vào báo cáo**, chỉ là ghi chú để nói khi trình bày và trả lời câu hỏi. Báo cáo vẫn trích nguồn model, dataset và bài hướng dẫn TensorFlow trong tài liệu tham khảo, và không ghi "tự xây" cho phần lấy từ nguồn khác.

Bảng dưới là **bản nháp**, sinh viên phải tự đọc và sửa cho đúng thực tế.

| Phần | Nguồn có sẵn | AI trợ giúp (Claude Code) | Sinh viên làm |
|---|---|---|---|
| Kiến trúc CNN | [Bài hướng dẫn của TensorFlow](https://www.tensorflow.org/tutorials/images/classification), giống từng lớp | Chuyển sang 10 nhãn, thêm trọng số cho nhãn ít ảnh | Chạy train trên Colab |
| Derm Foundation, DermFM-Zero | Google và nhóm tác giả DermFM-Zero | Tìm và so sánh các model, viết code trích đặc trưng | Nhận điều khoản, chạy trên Colab, chốt model |
| Dữ liệu | ISIC 2019, MILK10k, MCSI, 11k Hands, COCO | Viết code lấy ảnh, gộp nhãn, chia tập | *Tự điền: đã xem lại ảnh nhãn "healthy" chưa* |
| Lớp phân loại, đánh giá, xuất ONNX | Keras, scikit-learn, ONNX Runtime | Viết notebook, đề xuất quy tắc chọn model | Chạy thật, lấy số liệu, gửi lại lỗi để sửa |
| Web mới (`backend/`, `frontend/`) | FastAPI, Vue 3 | Viết code và test theo yêu cầu | Chốt phạm vi, công nghệ, bộ nhãn, giao diện |
| Giao diện | Font mã nguồn mở | Dựng các bản thiết kế thử | Chọn bản `sky` |
| Báo cáo, slide | *Tự điền* | Rà lỗi, gợi ý nội dung | *Tự điền* |

**Code cũ (`sc-be`, `sc-fe`) là đồ án trước của bạn sinh viên**, đã đưa ra khỏi project ngày 31/12/2026, chỉ còn trong lịch sử git:

- `sc-fe` dựng từ mẫu [reforge](https://github.com/arifszn/reforge) (giấy phép MIT).
- `sc-be`: `App.py`, `HIVE.py`, `utils.py` và `notebook.ipynb` **giống hệt từng byte** với repo công khai [vunglv-cntt/skincancer](https://github.com/vunglv-cntt/skincancer), tạo tháng 12/2023. README của `sc-be` còn ghi tên cuộc thi PoweringSTEMHacks.
- Web mới không dùng lại hai thư mục này. Báo cáo chỉ mô tả web mới, bỏ phần mô tả code cũ.
- File báo cáo còn sót nội dung "văn bản hành chính", BERT, ElasticSearch của đề tài khác. Phần nào lấy từ báo cáo khác thì phải viết lại, không chỉ xóa mấy chữ đó.

**Ghi chú để trả lời câu hỏi** (sửa lại cho đúng thực tế rồi nói bằng lời của mình):

| Câu hỏi | Ý trả lời |
|---|---|
| Em có dùng AI không? | Có. Em dùng Claude Code để viết phần lớn code web và notebook. Em chốt phạm vi, công nghệ, giao diện, chạy train và lấy số liệu. |
| CNN này em tự nghĩ ra à? | Không. Kiến trúc lấy từ bài hướng dẫn của TensorFlow, train từ đầu với 10 nhãn để làm mốc so sánh. |
| DermFM-Zero em tự train à? | Không. Đó là model có sẵn, chỉ lớp phân loại 10 nhãn được train thêm. |
| Trên hình minh họa, sao Derm Foundation đúng 6/8 còn model em chọn chỉ đúng 5/8? | Ảnh lấy tự động, mỗi bệnh một ảnh, em không chọn ảnh đẹp. 8 ảnh quá ít để so. Trên 1.747 ảnh test, DermFM-Zero đạt 0,771, Derm Foundation đạt 0,678. |
| Code cũ lấy ở đâu? | Là đồ án trước của bạn em. Em khảo sát, tìm ra các lỗi rồi làm lại web mới, không dùng lại code đó. Phần còn giữ là ý tưởng đề tài và kiến trúc CNN làm mốc so sánh. |

### Vấn đề đã giải quyết

Đây là phần nên chiếm nhiều chỗ nhất trong báo cáo. Mỗi vấn đề viết theo thứ tự: vấn đề, cách làm, kết quả đo được.

| Vấn đề | Cách làm | Kết quả |
|---|---|---|
| CNN train từ đầu nhận diện yếu | Dùng model nền có sẵn, chỉ train lớp phân loại | Balanced accuracy từ 0,517 lên 0,771 |
| Điểm có thể cao ảo vì model nền đã thấy ảnh test | Chấm riêng 1.498 ảnh chưa thấy | Còn 0,750, vẫn cao nhất |
| Nhiều ảnh chụp cùng một tổn thương | Chia tập theo tổn thương, không chia ngẫu nhiên | Không có tổn thương nằm ở cả train và test |
| Người dùng đưa ảnh da khỏe hoặc ảnh linh tinh | Thêm nhãn "healthy" và "invalid" | 1/602 ảnh ung thư bị báo nhầm vào hai nhãn này |
| Model bỏ sót ung thư khi chỉ xem nhãn cao nhất | Cảnh báo khi tổng xác suất ung thư từ 15% | Ảnh ung thư được cảnh báo từ 77,4% lên 96,3% |
| Model nặng, máy chủ không có GPU | Bỏ phần đọc văn bản, xuất ONNX | RAM từ 3,58 GB xuống 1,57 GB, 2,4 giây một ảnh |

Chưa giải quyết được, phải nói thẳng trong báo cáo và slide:

- Model vẫn gọi sai tên khoảng 1/3 ảnh melanoma. Mức cảnh báo giúp nhắc đi khám, không giúp gọi đúng tên bệnh.
- Báo nhầm nhiều: khoảng một nửa ảnh bệnh không phải ung thư, với ảnh chụp thường là hơn 2/3.
- Ảnh chụp thường chỉ đúng 58%.

### Câu hỏi hội đồng dễ hỏi

- Độ chính xác bao nhiêu, đo trên tập ảnh nào? Với ảnh chụp bằng điện thoại thì còn bao nhiêu?
- Vì sao trên hình minh họa, model được chọn lại đoán sai ảnh mà model khác đoán đúng?
- Phần nào bạn tự làm, phần nào tham khảo, phần nào AI viết? Mở một file bất kỳ và giải thích được không?
- Vì sao không tự nghĩ ra kiến trúc CNN mà lấy từ bài hướng dẫn?
- Ảnh test có bị trùng với ảnh train hoặc ảnh model nền đã học không?
- "Benign Moles" được tính thế nào? (Hiện là số ngẫu nhiên, phải bỏ hoặc thay trước khi bảo vệ.)
- Nếu app báo "Khỏe mạnh" cho người bị ung thư da thì sao?

## 8. Nhấn mạnh "hỗ trợ chẩn đoán"

Câu dùng thống nhất ở cả báo cáo và sản phẩm:

> Hệ thống hỗ trợ chẩn đoán, kết quả chỉ mang tính tham khảo và không thay thế chẩn đoán của bác sĩ da liễu.

### Trong báo cáo

| Vị trí | Hiện tại | Sửa thành |
|---|---|---|
| Mục 1.1, mục đích | "Giúp người dùng có thể tự chẩn đoán các bệnh ngoài da" | "Hỗ trợ người dùng nhận biết sớm dấu hiệu bất thường trên da để đi khám kịp thời" |
| Mục 1.1, mục đích | "Cung cấp thông tin đầy đủ và chính xác" | "Cung cấp thông tin tham khảo" |
| Quy mô dự án, kết luận | "Độ chính xác cao" | Số liệu đo được, kèm tên tập test |
| Kết luận chương 1 | "Giải quyết triệt để bài toán" | "Hỗ trợ giải quyết bài toán" |
| Lời mở đầu, kết luận | Chưa nói rõ giới hạn | Thêm câu thống nhất ở trên |
| Cuối chương thực nghiệm | Chưa có | Thêm mục "Giới hạn của hệ thống": dữ liệu, các bệnh không nhận diện được, nguy cơ bỏ sót ung thư |

### Trong sản phẩm

Giao diện hiện **chưa có cảnh báo nào** về việc này. Cần thêm:

| Vị trí | Nội dung |
|---|---|
| Trang Predict, trước khi tải ảnh | Câu thống nhất ở trên |
| Kết quả Predict và trang chi tiết lịch sử | "Dấu hiệu gợi ý: ..." thay cho việc chỉ hiện tên bệnh như một kết luận, kèm câu thống nhất |
| Kết quả thuộc nhóm ung thư | "Nên đi khám bác sĩ da liễu sớm để được kiểm tra." |
| Kết quả "Khỏe mạnh" | "Không thấy dấu hiệu bất thường trong ảnh. Nếu vùng da thay đổi hoặc bạn lo lắng, hãy đi khám." |
| "Confidence" | Đổi thành "Mức độ tin cậy của mô hình", vì đây không phải xác suất mắc bệnh |
| "Benign Moles" | Bỏ, vì đang là số ngẫu nhiên |
| Trang About | Mục đích và giới hạn của hệ thống |

## 9. Phạm vi web mới

### Chức năng

| Nhóm | Chức năng |
|---|---|
| Giữ lại | Đăng ký, đăng nhập, dự đoán, lịch sử, trang giới thiệu |
| Làm mới | Theo dõi vết da, phiếu PDF, trang quản trị |
| Bỏ | Đăng bài, like, bình luận, trả lời |
| Không làm | Kiểm tra chất lượng ảnh trước khi dự đoán, bản đồ vùng ảnh model chú ý (Grad-CAM), vai trò bác sĩ |

**1. Theo dõi vết da theo thời gian**

- Người dùng tạo một vết da, gồm tên và vị trí trên cơ thể, rồi gắn các lần dự đoán vào đó.
- Xem ảnh theo ngày và đặt hai ảnh cạnh nhau để so sánh.
- Hệ thống **không tự kết luận** vết da tốt lên hay xấu đi. Mức tin cậy của model thay đổi giữa hai ảnh không có nghĩa là bệnh thay đổi.
- Luôn hiện lời nhắc: "Nếu vết da thay đổi kích thước, màu sắc hoặc hình dạng, hãy đi khám bác sĩ da liễu."

**2. Phiếu PDF mang đi khám**

- Xuất từ một lần dự đoán hoặc từ một vết da đang theo dõi.
- Gồm ảnh, ngày tải lên, vị trí trên cơ thể, dấu hiệu gợi ý, mức độ tin cậy của mô hình và câu thống nhất ở mục 8.
- Tên phiếu là "Phiếu thông tin tham khảo", không dùng "Phiếu chẩn đoán" hay "Kết quả xét nghiệm".

**3. Trang quản trị**

- Xem danh sách, khóa và mở khóa tài khoản.
- Thống kê số người dùng, số lượt dự đoán theo ngày và theo nhãn.
- Thêm, sửa, xóa bài kiến thức về bệnh. Người dùng chỉ đọc.
- Admin **không xem được ảnh da và kết quả của từng người**. Tài khoản admin tạo bằng lệnh trên máy chủ, không tạo được từ trang đăng ký.

### Công nghệ

Bắt buộc bỏ React. Các phần còn lại được phép đổi, bảng dưới là đề xuất.

| Phần | Đề xuất | Lý do |
|---|---|---|
| Backend | FastAPI | Khớp với báo cáo; code Flask cũ có 4 lỗi nặng phải sửa |
| Dữ liệu | SQLite | Một file, không cần chạy server riêng |
| Giao diện | Vue 3, Vite | Thay React; không cần Nuxt vì đã có FastAPI và không cần SEO; code React cũ chỉ dùng để tham khảo luồng |
| Ảnh | Supabase Storage, bucket riêng tư, chỉ chủ ảnh xem được qua web | Thay cho base64 trong MongoDB; máy chủ hỏng hoặc hết hạn thì ảnh vẫn còn |

| Bảng | Nội dung |
|---|---|
| `users` | Tài khoản, mật khẩu đã băm, vai trò, trạng thái khóa |
| `lesions` | Vết da: chủ sở hữu, tên, vị trí trên cơ thể |
| `predictions` | Người dùng, vết da (có thể để trống), đường dẫn ảnh, nhãn, mức tin cậy, xác suất từng nhãn, tên model, thời gian |
| `articles` | Bài kiến thức về bệnh |

### Triển khai

| Việc | Nơi chạy |
|---|---|
| Train | Google Colab, vì danh sách máy EC2 của gói AWS free không có GPU |
| Web, backend, SQLite, model | Một máy AWS EC2 |
| Ảnh người dùng | Supabase Storage |
| Địa chỉ HTTPS | Cloudflare Tunnel |

| Máy EC2 (Singapore) | RAM | Giá nếu bật cả tháng, chưa tính ổ đĩa và IP |
|---|---|---|
| `t3.small` | 2 GB | khoảng $19 |
| `m7i-flex.large` | 8 GB | khoảng $87 |

- Backend chạy DermFM-Zero bằng file ONNX, đo trên Colab chỉ có CPU:

| | Nạp cả model bằng PyTorch | File ONNX |
|---|---|---|
| RAM cao nhất | 3,58 GB | 1,57 GB |
| Model xử lý một ảnh | 2,46 giây | 2,40 giây |

- Kết quả hai cách trên 5 ảnh demo giống nhau (lệch 0,0000). Hai cách đo trong cùng một phiên, mỗi cách một tiến trình riêng, bằng [`training/export_onnx.ipynb`](training/export_onnx.ipynb).
- Chọn `m7i-flex.large` (8 GB). `t3.small` có 2 GB, quá sát khi cộng thêm hệ điều hành và web. Tốc độ trên EC2 **chưa đo**.
- Gói AWS free hết sau 6 tháng hoặc khi hết credit, rồi tài khoản tự đóng. Cần so ngày hết hạn với ngày bảo vệ và chỉ bật máy khi cần.
- Không có tên miền thì link tạm của Cloudflare đổi mỗi lần chạy lại.
- Ảnh ở Supabase Storage (gói Free, 1 GB), database SQLite trên ổ đĩa có mã hóa của máy EC2. Supabase không chạy được model vì hàm của họ chỉ có 256 MB RAM.
- Web chỉ nghe trong máy chủ, bên ngoài vào qua Cloudflare Tunnel nên không phải mở cổng web. Phần này và sơ đồ trong [deploy/README.md](deploy/README.md) nên đưa vào báo cáo; slide chỉ cần một sơ đồ.

## 10. Việc cần làm tiếp

Theo dõi trong [TODO.md](TODO.md).

## 11. Nguồn tham khảo

- Derm Foundation: [model card](https://developers.google.com/health-ai-developer-foundations/derm-foundation/model-card), [BiT](https://arxiv.org/abs/1912.11370)
- DermFM-Zero: [GitHub](https://github.com/SiyuanYan1/DermFM-Zero), [Hugging Face](https://huggingface.co/redlessone/DermFM-Zero)
- MedSigLIP: [model card](https://developers.google.com/health-ai-developer-foundations/medsiglip/model-card)
- Benchmark độc lập các model nền trên ảnh soi da: [arXiv 2601.12382](https://arxiv.org/html/2601.12382v1)
- DINOv2-SkinDisease: [Hugging Face](https://huggingface.co/Jayanth2002/dinov2-base-finetuned-SkinDisease), [arXiv 2407.14757](https://arxiv.org/abs/2407.14757)
- Giải nhất SIIM-ISIC 2020: [arXiv 2010.05351](https://arxiv.org/abs/2010.05351)
- AWS: [gói Free](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html), [máy EC2 được dùng](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-free-tier-usage.html)
- Cloudflare: [link tạm của Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/do-more-with-tunnels/trycloudflare/)
- EfficientNet-B0: [Hugging Face](https://huggingface.co/adeIaide/skin-lesion-7class-efficientnet)

Kết quả của hệ thống chỉ để tham khảo, không thay thế chẩn đoán của bác sĩ.
