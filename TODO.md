# Việc cần làm tiếp

Cập nhật: 31/12/2026. Làm xong việc nào thì đổi `[ ]` thành `[x]`.

Thứ tự: **hoàn thành sản phẩm** (Model, Web, Đưa lên mạng) → **cập nhật báo cáo** → **làm slide, tập duyệt**.

## Làm trước

- [ ] Hỏi giảng viên: có được dùng model đã train sẵn (transfer learning) không, và có cần đổi tên đề tài đã đăng ký không. Câu trả lời quyết định chương 2.
- [ ] Hủy API key Google cũ của `sc-be` nếu là key của mình. File chứa key đã xóa khỏi máy, nhưng key vẫn còn hiệu lực cho tới khi hủy.
- [ ] Chuyển [repo GitHub](https://github.com/DucGiDay/diagnosis-of-skin-diseases) sang **riêng tư**.

## Model

Chi tiết ở mục 6 của [SURVEY.md](SURVEY.md). Notebook: [train_10_labels_v2.0.ipynb](training/train_10_labels_v2.0.ipynb).

- [x] Nhận điều khoản Derm Foundation và DermFM-Zero trên Hugging Face, tạo token loại Read.
- [x] Chạy notebook trên Colab với `QUICK_TEST = True` để tìm lỗi.
- [ ] Xem lại ảnh nhãn "healthy", bỏ ảnh dính tổn thương.
- [x] Chạy chính thức với `QUICK_TEST = False`, lưu bảng số liệu và hình.
- [x] Chọn model tốt hơn trong hai ứng viên: DermFM-Zero.
- [x] Đo thời gian xử lý một ảnh và RAM của DermFM-Zero khi chỉ có CPU: 2,4 giây, 1,57 GB.
- [x] Ghép model thật vào hàm `predict()` trong [backend/model.py](backend/model.py).
- [x] Chép `skin_model.onnx` từ Google Drive vào `backend/data/`, chạy web và thử bằng ảnh demo.
- [x] Chọn mức cảnh báo ung thư bằng [choose_warning_level.ipynb](training/choose_warning_level.ipynb): 15%.
- [x] Sắp xếp lại notebook từ Colab, ghi cách chạy vào [README.md](README.md).
- [x] Đo riêng trên ảnh chụp thường bằng [evaluate_saved.ipynb](training/evaluate_saved.ipynb): DermFM-Zero vẫn hơn Derm Foundation.
- [x] Đo mức cảnh báo 15% trên ảnh chụp thường: cảnh báo được 97% ảnh ung thư, báo nhầm 69% ảnh bệnh khác.
- [x] Vẽ lại hình bằng [report_figures.ipynb](training/report_figures.ipynb), lưu ở `skin_cancer_train/report` trên Drive.
- [x] Đo lại RAM bản PyTorch bằng [export_onnx.ipynb](training/export_onnx.ipynb): 3,58 GB.

## Web

- [ ] Thử trên điện thoại thật, nhất là nút Chụp ảnh.
- [x] Điền độ chính xác vào [trang Giới thiệu](frontend/src/pages/About.vue).
- [x] Soạn nháp 8 bài kiến thức trong [articles/](articles/), bài nào cũng có nguồn.
- [x] Đọc lại và đăng 8 bài lên web trên máy bằng `python add_articles.py` trong `backend/`.
- [x] Viết [README.md](README.md) hướng dẫn cài và chạy project.

## Đưa lên mạng

Làm theo từng bước trong [deploy/README.md](deploy/README.md).

- [ ] So ngày hết hạn gói AWS free với ngày bảo vệ.
- [x] Chốt chỗ lưu: ảnh ở Supabase Storage, database SQLite trên máy chủ. Code đã xong.
- [x] Tạo project Supabase và bucket `skin-images`, thử bằng Supabase thật trên máy mình.
- [ ] Tạo máy `m7i-flex.large`, cài web, lấy link Cloudflare.
- [ ] Đo tốc độ và RAM trên EC2, ghi vào mục 9 của [SURVEY.md](SURVEY.md) để đưa vào báo cáo.
- [ ] Đăng ký tên miền `id.vn` nếu muốn link cố định.
- [ ] Thử lại toàn bộ luồng demo trên bản đã đưa lên mạng.

## Yêu cầu của giám thị

Tập trung vào vấn đề đã giải quyết, nói rõ phần tự làm, phần tham khảo, phần AI trợ giúp. Không trung thực thì không đạt. Phần nguồn gốc và AI chỉ để nói khi trình bày và trả lời câu hỏi, không đưa vào báo cáo. Chi tiết ở mục 7 của [SURVEY.md](SURVEY.md).

- [ ] Hỏi giám thị: "báo cáo" là bản viết hay phần trình bày? Nếu là bản viết thì phải thêm mục này vào.
- [ ] Tự đọc và sửa bảng cùng ghi chú trả lời câu hỏi cho đúng thực tế.
- [x] Làm rõ nguồn của `sc-be`, `sc-fe`: đồ án trước của bạn sinh viên.
- [ ] Đổi tên "CNN tự xây" trong báo cáo và slide (code vẽ hình đã đổi), vì kiến trúc lấy từ bài hướng dẫn của TensorFlow.
- [ ] Viết lại các phần báo cáo lấy từ đề tài khác, không chỉ xóa chữ.

## Báo cáo

Chi tiết ở mục 7 và 8 của [SURVEY.md](SURVEY.md).

- [ ] Bỏ các chỗ còn sót "văn bản hành chính", BERT, ElasticSearch.
- [ ] Sửa các lỗi còn lại trong danh sách ở mục 7: khảo sát thiếu căn cứ, lỗi trình bày, "chuẩn đoán" thành "chẩn đoán"...
- [ ] Đổi phần công nghệ sang Vue 3, FastAPI, SQLite; chỗ nào còn tên Doctor V thì đổi thành SkinSight.
- [ ] Bỏ chức năng không còn (đăng bài, like, bình luận), thêm theo dõi vết da, phiếu PDF, trang quản trị.
- [ ] Thay hình chụp giao diện cũ bằng giao diện mới.
- [ ] Viết lại chương 2 và kết luận theo số liệu thật.
- [ ] Nhấn mạnh hệ thống chỉ **hỗ trợ chẩn đoán**, không thay thế bác sĩ.

## Slide và tập duyệt

- [ ] Làm slide theo bảng "Đưa vào báo cáo và slide" ở mục 6 của [SURVEY.md](SURVEY.md).
- [ ] Tập giải thích từng file code mà không nhìn tài liệu.
- [ ] Tập trả lời các câu hỏi ở mục 7 của [SURVEY.md](SURVEY.md).

## Dọn dẹp khi xong việc

- [x] Đưa `sc-be` và `sc-fe` ra khỏi project. Lịch sử git vẫn còn hai thư mục này.
- [ ] Xóa docs không cần thiết: `SURVEY.md`, `DESIGN_BRIEF.md`, các bản thiết kế thử trong `design/`, và chính file này.

## Đã xong

- [x] Khảo sát, chốt phạm vi web và cách so sánh model
- [x] Backend đủ API, có test
- [x] Giao diện SkinSight cho tất cả các trang
- [x] Notebook train 10 nhãn, đã chạy thử phần train và chấm điểm bằng ảnh tự tạo
