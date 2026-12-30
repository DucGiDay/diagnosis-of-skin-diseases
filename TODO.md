# Việc cần làm tiếp

Cập nhật: 30/12/2026. Làm xong việc nào thì đổi `[ ]` thành `[x]`.

## Làm trước

- [ ] Hỏi giảng viên: có được dùng model đã train sẵn (transfer learning) không, và có cần đổi tên đề tài đã đăng ký không. Câu trả lời quyết định chương 2.
- [ ] Hủy API key Google cũ trong `sc-be/.streamlit/secrets.toml` nếu là key của mình. File này không nằm trong git.
- [ ] Chuyển [repo GitHub](https://github.com/DucGiDay/diagnosis-of-skin-diseases) sang **riêng tư**.

## Model

Chi tiết ở mục 6 của [SURVEY.md](SURVEY.md). Notebook: [train_10_labels.ipynb](sc-be/model/train_10_labels.ipynb).

- [ ] Nhận điều khoản Derm Foundation và DermFM-Zero trên Hugging Face, tạo token loại Read.
- [ ] Chạy notebook trên Colab với `QUICK_TEST = True` để tìm lỗi. Phần tải ảnh thật và nạp hai model nền chưa được chạy thử.
- [ ] Xem lại ảnh nhãn "healthy", bỏ ảnh dính tổn thương.
- [ ] Chạy chính thức với `QUICK_TEST = False`, lưu bảng số liệu và hình.
- [ ] Chọn model tốt hơn trong hai ứng viên, đo thời gian xử lý một ảnh khi chỉ có CPU.
- [ ] Ghép model thật vào hàm `predict()` trong [backend/model.py](backend/model.py), đổi `MODEL_NAME` để web bỏ dòng "Kết quả mô phỏng".

## Web

- [ ] Thử trên điện thoại thật, nhất là nút Chụp ảnh.
- [ ] Điền độ chính xác vào [trang Giới thiệu](frontend/src/pages/About.vue), đang để `[SỐ LIỆU SAU KHI TRAIN]`.
- [ ] Viết các bài kiến thức, bài nào cũng phải có nguồn tham khảo.
- [ ] Viết README hướng dẫn cài và chạy project.

## Đưa lên mạng

Chi tiết ở mục 9 của [SURVEY.md](SURVEY.md).

- [ ] So ngày hết hạn gói AWS free với ngày bảo vệ.
- [ ] Chọn máy EC2 theo RAM và tốc độ đã đo, chạy web qua Cloudflare Tunnel.
- [ ] Thử lại toàn bộ luồng demo trên bản đã đưa lên mạng.

## Báo cáo

Chi tiết ở mục 7 và 8 của [SURVEY.md](SURVEY.md).

- [ ] Bỏ các chỗ còn sót "văn bản hành chính", BERT, ElasticSearch.
- [ ] Sửa các lỗi còn lại trong danh sách ở mục 7: khảo sát thiếu căn cứ, lỗi trình bày, "chuẩn đoán" thành "chẩn đoán"...
- [ ] Đổi phần công nghệ sang Vue 3, FastAPI, SQLite; chỗ nào còn tên Doctor V thì đổi thành SkinSight.
- [ ] Bỏ chức năng không còn (đăng bài, like, bình luận), thêm theo dõi vết da, phiếu PDF, trang quản trị.
- [ ] Thay hình chụp giao diện cũ bằng giao diện mới.
- [ ] Viết lại chương 2 và kết luận theo số liệu thật.
- [ ] Nhấn mạnh hệ thống chỉ **hỗ trợ chẩn đoán**, không thay thế bác sĩ.

## Dọn dẹp khi xong việc

- [ ] Xóa docs không cần thiết: `SURVEY.md`, `DESIGN_BRIEF.md`, các bản thiết kế thử trong `design/`, và chính file này.

## Đã xong

- [x] Khảo sát, chốt phạm vi web và cách so sánh model
- [x] Backend đủ API, có test
- [x] Giao diện SkinSight cho tất cả các trang
- [x] Notebook train 10 nhãn, đã chạy thử phần train và chấm điểm bằng ảnh tự tạo
