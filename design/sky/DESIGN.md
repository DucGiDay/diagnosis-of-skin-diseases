# Kiểm tra ảnh

[Mở bản tương tác](image-check.html) · [Máy tính](image-check-1440.png) · [Máy tính bảng](image-check-768.png) · [Điện thoại](image-check-375.png)

Bản này chỉ thay đổi màn kiểm tra ảnh. Các liên kết khác mở lại các màn mẫu trong thư mục cha. Giữ nguyên cấu trúc thư mục để tải được phông chữ từ `../taste` và `../preview`.

## Bố cục

Menu ngang dành chiều rộng cho khung chọn ảnh. Cảnh hồ trong tấm ảnh nhỏ được lặp lại ở hai cạnh khung. Khi người dùng chọn ảnh, toàn bộ minh họa biến mất để họ xem rõ ảnh của mình.

- Khối chính rộng tối đa 1100 px. Ba mục hướng dẫn chia đều chiều ngang với khoảng cách 16 px.
- Từ 960 px trở xuống, menu mở bằng nút ở góc trên bên phải và đóng bằng phím Escape hoặc khi rời vùng điều hướng.
- Từ 700 px trở xuống, hướng dẫn chuyển thành danh sách dọc. Thiết bị cảm ứng và màn hình nhỏ có thêm nút chụp. Trình duyệt và hệ điều hành quyết định cách mở máy ảnh.
- Nút **Xem ví dụ** dùng cùng một minh họa ở hai cách chụp để người xem thấy ảnh hưởng của ánh sáng, độ nét và vị trí trong khung.

## Quy ước trong image-check.css

| Biến | Giá trị | Cách dùng |
| --- | --- | --- |
| `--ink` | #0b2e5e | Tiêu đề và chữ chính |
| `--muted` | #425e80 | Lưu ý và hướng dẫn |
| `--header-blue` | #0764ce | Nền thanh điều hướng của bản Sky với chữ trắng |
| `--sun` | #ffc44d | Gạch dưới mục đang mở, mũi tên tải ảnh, mặt trời và chi tiết biểu tượng |
| `--blue` | #005ce0 | Nút chính, liên kết và mục đang mở trong menu điện thoại |
| `--sky` | #e6f4ff | Nền vùng chọn ảnh |
| `--heading` | 32 / 27 px | Manrope cho tiêu đề chính |
| `--body` | 16 px | Instrument Sans và Manrope cho dấu tiếng Việt |
| `--space` | 24–64 / 18 / 14 px | Lề ngoài theo chiều rộng màn hình |
| `--radius` | 22 / 18 px | Khung chọn ảnh và hộp ví dụ |

## Phạm vi bản mẫu

Ảnh JPG, PNG, WEBP tối đa 10 MB được đọc tại máy. Có thể thử kéo thả, chọn lại, tệp sai định dạng, ảnh hỏng và ảnh quá lớn. Khi bấm **Kiểm tra ảnh**, bản mẫu hiển thị trạng thái chờ rồi mở trang kết quả mô phỏng. Dòng tự lưu mô tả hành vi dự kiến của sản phẩm. Bản mẫu chưa gửi ảnh, lưu lịch sử hay quản lý phiên đăng nhập.

Các tệp SVG trong thư mục này được vẽ cho bản mẫu. Hình vết da dùng để minh họa cách chụp. Ba tệp PNG là ảnh chụp giao diện bằng trình duyệt.
