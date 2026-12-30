# Kết quả khảo sát: web hỗ trợ nhận diện bệnh ngoài da

Ngày tổng hợp: 30/12/2026

Dự án không còn dùng tên "Doctor V", tên mới chưa chốt. Giao diện bắt buộc đổi, không dùng React nữa. MongoDB không còn là bắt buộc.

> **Nguyên tắc bắt buộc:** đây là sản phẩm **hỗ trợ chẩn đoán**, không tự đưa ra chẩn đoán và không thay thế bác sĩ. Báo cáo và giao diện đều phải nhấn mạnh điều này (mục 8).

## 1. Kết luận chính

1. **Hướng làm:** so sánh ba model trên cùng dữ liệu và cùng tập test, rồi lấy model tốt hơn trong hai model nền.
   - Mốc so sánh: CNN tự xây (kiến trúc của project).
   - Ứng viên 1: Derm Foundation (Google) + tự train lớp phân loại cuối.
   - Ứng viên 2: DermFM-Zero + tự train lớp phân loại cuối.
2. **Câu chuyện để bảo vệ:** CNN tự xây còn yếu → áp dụng transfer learning → so sánh kết quả.
3. **10 nhãn:** 8 nhóm tổn thương da, "Khỏe mạnh" và "Ảnh không phù hợp".
4. **Báo cáo phải sửa một số lỗi nặng dù chọn model nào**, nhất là phần sót của đề tài "văn bản hành chính" và việc chưa có số liệu (mục 7).
5. **Chưa có kết quả train nào.** Notebook so sánh đã viết nhưng chưa chạy.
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

Notebook: [`sc-be/model/train_10_nhan.ipynb`](sc-be/model/train_10_nhan.ipynb), chạy trên Google Colab vì máy không có GPU NVIDIA.

**Trạng thái: chưa chạy kiểm tra.** Phần tải ảnh và chia tập từng chạy được ở bản trước trên mẫu nhỏ, sau đó cách lấy ảnh "Khỏe mạnh" đã sửa lại. Phần CNN, Derm Foundation, DermFM-Zero và so sánh là mới viết, chưa chạy lần nào, nên có thể gặp lỗi ở lần chạy đầu.

### Các bước

1. Nhận điều khoản trên Hugging Face ở [Derm Foundation](https://huggingface.co/google/derm-foundation) và [DermFM-Zero](https://huggingface.co/redlessone/DermFM-Zero), tạo token loại Read.
2. Mở notebook trên Colab, bật GPU, chạy với `THU_NHANH = True` để tìm lỗi. Số liệu lần này không dùng cho báo cáo.
3. Xem lại ảnh nhãn "healthy", bỏ ảnh dính tổn thương.
4. Đổi `THU_NHANH = False`, chạy lại từ ô cấu hình.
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

Bảng kết quả, chỉ điền sau khi train thật:

| Model | Accuracy | Balanced accuracy | Macro F1 | Phát hiện melanoma |
|---|---|---|---|---|
| CNN tự xây | | | | |
| Derm Foundation + lớp phân loại | | | | |
| DermFM-Zero + lớp phân loại | | | | |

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

Ổn, nếu ghi rõ phần nào có sẵn và phần nào tự làm. Phần tự làm gồm: chuẩn bị dữ liệu 10 nhãn, CNN tự xây, train lớp phân loại, đánh giá so sánh và tích hợp vào web. Nên hỏi giảng viên hướng dẫn trước khi viết lại chương 2.

### Câu hỏi hội đồng dễ hỏi

- Độ chính xác bao nhiêu, đo trên tập ảnh nào?
- Phần nào bạn tự làm, phần nào là model có sẵn?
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
| Ảnh | Lưu file trên máy chủ, chỉ chủ ảnh tải được | Thay cho base64 trong MongoDB |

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
| Web, backend, SQLite | Một máy AWS EC2 |
| Địa chỉ HTTPS | Cloudflare Tunnel |

| Máy EC2 (Singapore) | RAM | Giá nếu bật cả tháng, chưa tính ổ đĩa và IP |
|---|---|---|
| `t3.small` | 2 GB | khoảng $19 |
| `m7i-flex.large` | 8 GB | khoảng $87 |

- Derm Foundation nặng khoảng 1,5 GB, DermFM-Zero khoảng 1,7 GB. Máy 8 GB nhiều khả năng đủ RAM, nhưng **chưa thử và chưa đo tốc độ**.
- Gói AWS free hết sau 6 tháng hoặc khi hết credit, rồi tài khoản tự đóng. Cần so ngày hết hạn với ngày bảo vệ và chỉ bật máy khi cần.
- Không có tên miền thì link tạm của Cloudflare đổi mỗi lần chạy lại.

## 10. Việc cần làm tiếp

| Ưu tiên | Việc |
|---|---|
| 1 | Hỏi giảng viên: có được dùng model đã train sẵn (transfer learning) không, và tên đề tài nếu cần đổi tên đã đăng ký |
| 2 | Nhận điều khoản hai model, chạy notebook trên Colab ở chế độ thử nhanh |
| 3 | Đẩy project lên repo GitHub riêng tư; hủy API key Google cũ trong `sc-be/.streamlit/secrets.toml` (file này không nằm trong git) |
| 4 | Dọn nội dung "văn bản hành chính", BERT, ElasticSearch khỏi báo cáo |
| 5 | Chạy notebook chính thức, lấy số liệu, chọn model, đo tốc độ trên CPU |
| 6 | Thiết kế giao diện theo [`MO_TA_THIET_KE.md`](MO_TA_THIET_KE.md), rồi làm web theo mục 9. Thư mục `backend/` đã có đủ API cho các chức năng ở mục 9, nhưng dự đoán vẫn dùng model mô phỏng; giao diện chưa làm. Thứ tự làm giao diện: đăng nhập, dự đoán, lịch sử trước; sau đó theo dõi vết da, phiếu PDF, trang quản trị. Có sẵn cảnh báo "hỗ trợ chẩn đoán" (mục 8) và không còn "Benign Moles" ngẫu nhiên |
| 7 | Đưa web lên AWS, thử lại toàn bộ luồng demo |
| 8 | Viết lại chương 2 và kết luận theo kết quả thật, nhấn mạnh vai trò hỗ trợ chẩn đoán |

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
