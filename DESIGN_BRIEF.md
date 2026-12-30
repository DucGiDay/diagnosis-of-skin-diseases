# Mô tả để thiết kế giao diện: web hỗ trợ nhận diện bệnh ngoài da

File này dành cho người hoặc agent làm mockup và design. Đọc riêng file này là đủ, không cần xem code. Sau khi có design, một agent khác sẽ code bằng Vue 3.

## 1. Việc cần làm

Thiết kế toàn bộ giao diện của web theo các màn hình ở mục 5, cho cả điện thoại và máy tính.

**Kết quả cần trả về, đặt trong thư mục `design/`:**

1. Mockup từng màn hình ở hai cỡ: 375 px và 1440 px. Ưu tiên HTML và CSS thuần, mỗi màn hình một file. Nếu làm bằng Figma thì gửi link kèm ảnh PNG.
2. Các trạng thái ghi ở từng màn hình: trống, đang tải, lỗi. Không chỉ vẽ trường hợp đẹp nhất.
3. File `design/DESIGN.md` gồm: màu, font, cỡ chữ, khoảng cách, bo góc (dạng biến CSS), danh sách thành phần dùng chung và lý do ngắn gọn cho các lựa chọn chính.

**Không cần làm:** code Vue, code backend, logo chính thức, nội dung y khoa.

## 2. Bối cảnh

- Đây là đồ án tốt nghiệp. Web sẽ được demo trước hội đồng, nên luồng chính phải hiểu được ngay khi nhìn.
- Người dùng tải ảnh một vùng da lên. Model AI gợi ý dấu hiệu gần nhất trong 10 nhãn. Người dùng lưu lại, theo dõi vết da theo thời gian và in phiếu mang đi khám.
- Tên dự án là **SkinSight**, **không dùng tên cũ "Doctor V"**. Không tự vẽ logo. Bản thiết kế đã chốt là [`design/sky/`](design/sky/DESIGN.md).
- Toàn bộ giao diện bằng tiếng Việt.

**Ba loại người xem:**

| Ai | Cần gì |
|---|---|
| Khách (chưa đăng nhập) | Hiểu web làm gì, đọc kiến thức, đăng ký |
| Người dùng | Kiểm tra ảnh, xem lại, theo dõi vết da, xuất phiếu PDF |
| Admin | Quản lý tài khoản, xem thống kê, viết bài kiến thức |

Người dùng có thể đang lo lắng về một vết trên da, thường chụp và xem bằng điện thoại. Giọng điệu cần bình tĩnh, rõ ràng, không hù dọa và không trấn an quá mức.

## 3. Quy tắc bắt buộc

Đây là web **hỗ trợ chẩn đoán**, không đưa ra chẩn đoán. Quy tắc này quan trọng hơn mọi lựa chọn thẩm mỹ.

1. **Câu thống nhất** phải hiện ở màn hình kiểm tra ảnh, màn hình kết quả, phiếu PDF và trang giới thiệu, đọc được dễ dàng, không giấu trong tooltip hay chữ nhỏ mờ:
   > Hệ thống hỗ trợ chẩn đoán, kết quả chỉ mang tính tham khảo và không thay thế chẩn đoán của bác sĩ da liễu.
2. **Không trình bày tên bệnh như một kết luận.** Luôn viết "Dấu hiệu gợi ý: ...".
3. **Phần trăm phải ghi là "Mức độ tin cậy của mô hình".** Không gọi là "nguy cơ" hay "xác suất mắc bệnh", không vẽ dạng đồng hồ đo mức nguy hiểm.
4. **Không dùng dấu tích xanh hoặc màu xanh kiểu "an toàn" cho kết quả "Không thấy dấu hiệu bất thường".** Model có thể bỏ sót.
5. **Kết quả cần đi khám phải nổi bật ở lời khuyên**, không nổi bật ở tên bệnh. Tránh cảnh báo đỏ toàn màn hình.
6. **Không chỉ dùng màu để truyền ý nghĩa.** Luôn có chữ đi kèm.
7. **Theo dõi vết da không được kết luận tốt lên hay xấu đi.** Không vẽ mũi tên tăng giảm hay biểu đồ mức tin cậy theo thời gian.
8. **Admin không xem được ảnh da và kết quả của từng người.** Chỉ có số liệu tổng hợp.
9. **Không bịa số liệu, lời khen của người dùng, chứng nhận, tên bác sĩ hay bệnh viện hợp tác.**

## 4. Cấu trúc trang

| Khu vực | Mục điều hướng |
|---|---|
| Khách | Giới thiệu, Kiến thức, Đăng nhập, Đăng ký |
| Người dùng | Kiểm tra ảnh, Lịch sử, Vết da của tôi, Kiến thức, Giới thiệu, Đăng xuất |
| Admin | Thống kê, Người dùng, Bài kiến thức, Đăng xuất |

- Sau khi đăng nhập, người dùng vào thẳng **Kiểm tra ảnh**, admin vào **Thống kê**.
- Trên điện thoại vẫn phải tới được mọi mục.
- Luồng chính: Đăng nhập → Kiểm tra ảnh → Kết quả → Gắn vào vết da hoặc Xuất phiếu PDF.

## 5. Các màn hình

Backend đã có API cho mọi màn hình (mục 7), riêng model vẫn là mô phỏng.

### 5.1 Đăng nhập và Đăng ký

- Mỗi form có đúng 2 trường: tên đăng nhập, mật khẩu. Có link chuyển qua lại giữa hai form.
- Gợi ý ở form đăng ký: tên từ 3 đến 30 ký tự, mật khẩu ít nhất 8 ký tự.
- Đăng ký xong thì vào web luôn.
- Trạng thái: đang gửi, lỗi (câu chữ ở mục 6).
- **Không vẽ:** quên mật khẩu, email, đăng nhập bằng Google, ảnh đại diện. Hệ thống không có các phần này.

### 5.2 Kiểm tra ảnh (màn hình quan trọng nhất)

- Câu thống nhất hiện **trước** khi tải ảnh.
- Vùng chọn ảnh: bấm để chọn, kéo thả trên máy tính, chụp hoặc chọn từ thư viện trên điện thoại.
- Ghi rõ: JPG, PNG hoặc WEBP, tối đa 10 MB.
- Gợi ý chụp ngắn: đủ sáng, rõ nét, vùng da nằm giữa ảnh.
- Sau khi chọn: xem trước ảnh, nút **Kiểm tra ảnh**, nút **Chọn ảnh khác**.
- Trạng thái: chưa chọn ảnh, đã chọn, đang xử lý, lỗi.
- Đang xử lý có thể mất vài giây và không biết trước bao lâu. Không vẽ thanh phần trăm giả.

### 5.3 Kết quả

Dùng chung cho kết quả vừa có và khi mở lại từ lịch sử. Mọi kết quả đều được lưu tự động.

Nội dung theo thứ tự quan trọng:

1. Ảnh đã tải lên.
2. Dòng chính, tùy trường hợp ở bảng dưới.
3. Lời khuyên (`advice`).
4. Mức độ tin cậy của mô hình.
5. Ba nhãn có mức tin cậy cao nhất, có nút mở ra xem đủ 10 nhãn.
6. Câu thống nhất.
7. Ngày giờ kiểm tra, tên model.
8. Hành động: Gắn vào vết da, Xuất phiếu PDF, Kiểm tra ảnh khác, Xóa.

| Trường hợp | Dòng chính | Lưu ý |
|---|---|---|
| Cần đi khám (`see_doctor: true`) | Dấu hiệu gợi ý: Ung thư hắc tố | Lời khuyên đi khám là phần nổi bật nhất |
| Dấu hiệu khác | Dấu hiệu gợi ý: Nốt ruồi | Vẫn có lời khuyên đi khám nếu lo lắng |
| Không thấy bất thường (`healthy`) | Không thấy dấu hiệu bất thường trong ảnh | Xem quy tắc 4 ở mục 3 |
| Ảnh không phù hợp (`invalid`) | Ảnh không phù hợp | Ẩn mức tin cậy, danh sách nhãn, nút PDF và nút gắn vết da. Hành động chính là chọn ảnh khác |
| Hai nhãn đầu sát nhau, ví dụ 49% và 48% | Như trên | Danh sách ba nhãn phải làm người xem thấy ngay là model không chắc |

- Khi `model_name` là "mô phỏng", hiện dòng "Kết quả mô phỏng, chưa dùng model thật".
- Phần trăm làm tròn số nguyên, nhỏ hơn 1% thì ghi "<1%".
- Xóa phải có bước xác nhận: "Xóa kết quả này? Ảnh cũng bị xóa và không khôi phục được."

### 5.4 Lịch sử

- Danh sách mới nhất trước. Mỗi mục có ảnh nhỏ, dấu hiệu gợi ý, ngày giờ, tên vết da nếu đã gắn.
- Lọc theo dấu hiệu.
- Bấm vào thì mở màn hình Kết quả.
- Trạng thái: chưa có kết quả nào (kèm nút Kiểm tra ảnh), lọc không ra kết quả (kèm nút bỏ lọc), đang tải, lỗi.

### 5.5 Vết da của tôi

- Danh sách vết da: ảnh gần nhất, tên, vị trí trên cơ thể, số ảnh, ngày chụp gần nhất.
- Tạo vết da: tên (ví dụ "Nốt ở vai trái") và vị trí chọn từ danh sách: Đầu và mặt, Cổ, Ngực, Bụng, Lưng, Tay trái, Tay phải, Chân trái, Chân phải, Khác.
- Từ màn hình Kết quả, nút "Gắn vào vết da" cho chọn vết có sẵn hoặc tạo mới.
- Trạng thái: chưa có vết da nào (giải thích ngắn chức năng này để làm gì), đang tải, lỗi.

### 5.6 Chi tiết vết da và so sánh

- Các ảnh theo thứ tự ngày.
- Chọn hai ảnh để đặt cạnh nhau, mỗi ảnh ghi rõ ngày. Ở điện thoại vẫn phải so sánh được dễ dàng.
- Luôn hiện lời nhắc:
  > Nếu vết da thay đổi kích thước, màu sắc hoặc hình dạng, hãy đi khám bác sĩ da liễu.
- Ghi chú: ảnh chụp ở khoảng cách và ánh sáng khác nhau có thể làm vết da trông khác đi.
- Hành động: thêm ảnh mới, xuất phiếu PDF, sửa tên và vị trí, xóa vết da.
- Xóa vết da phải xác nhận: "Xóa vết da này? Các kết quả đã gắn vẫn còn trong Lịch sử."
- Trạng thái: mới có 1 ảnh nên chưa so sánh được, đang tải, lỗi.

### 5.7 Phiếu PDF

- Khổ A4 dọc, in đen trắng vẫn đọc được.
- Tiêu đề: **Phiếu thông tin tham khảo**. Không dùng "Phiếu chẩn đoán" hay "Kết quả xét nghiệm".
- Nội dung: ảnh, ngày tải lên, vị trí trên cơ thể nếu có, dấu hiệu gợi ý, mức độ tin cậy của mô hình, tên model, câu thống nhất.
- Có khoảng trống "Ghi chú của bác sĩ" để viết tay.
- Hai kiểu: phiếu một ảnh, và phiếu một vết da có nhiều ảnh theo ngày.

### 5.8 Kiến thức

- Danh sách bài và trang đọc bài. Người dùng chỉ đọc, không bình luận, không like.
- Mỗi bài có tiêu đề, nội dung, nguồn tham khảo, ngày cập nhật.
- Dùng `[NỘI DUNG BÀI VIẾT]` làm chỗ giữ, không tự viết nội dung y khoa.
- Trạng thái: chưa có bài, đang tải, lỗi.

### 5.9 Giới thiệu

- Mục đích của hệ thống, cách dùng, câu thống nhất.
- **Giới hạn của hệ thống:** chỉ nhận 8 nhóm tổn thương da liên quan tới ung thư, không nhận diện mụn, chàm, vảy nến; có thể bỏ sót ung thư.
- Độ chính xác: ghi `[SỐ LIỆU SAU KHI TRAIN]`, chưa có số thật.
- Trang này cũng là trang đầu tiên khách nhìn thấy, nên có lối vào Đăng ký.

### 5.10 Admin: Thống kê

- Tổng số người dùng, số lượt kiểm tra theo ngày, số lượt theo từng nhãn.
- Mọi con số trong mockup phải ghi rõ là dữ liệu mẫu.
- Trạng thái: chưa có dữ liệu, đang tải, lỗi.

### 5.11 Admin: Người dùng

- Bảng: tên đăng nhập, ngày tạo, trạng thái (Đang hoạt động, Đã khóa), nút Khóa hoặc Mở khóa. Có ô tìm theo tên.
- Khóa phải có bước xác nhận.
- Không có nút xem ảnh hay kết quả của người dùng.

### 5.12 Admin: Bài kiến thức

- Danh sách bài, nút thêm, sửa, xóa (có xác nhận).
- Form: tiêu đề, nội dung, nguồn tham khảo.
- Trạng thái: chưa có bài, đang lưu, lỗi khi lưu mà không mất nội dung đang viết.

### 5.13 Trang chung

- Không tìm thấy trang, mất kết nối tới máy chủ, hết phiên đăng nhập.

## 6. Câu chữ có sẵn

**10 nhãn** (dùng đúng tên này):

| Mã | Tên hiển thị | Cần đi khám |
|---|---|---|
| `melanoma` | Ung thư hắc tố | Có |
| `basal cell carcinoma` | Ung thư biểu mô tế bào đáy | Có |
| `squamous cell carcinoma` | Ung thư biểu mô tế bào vảy | Có |
| `actinic keratosis` | Dày sừng quang hóa | Có |
| `nevus` | Nốt ruồi | |
| `benign keratosis` | Dày sừng lành tính | |
| `dermatofibroma` | U xơ da | |
| `vascular lesion` | Tổn thương mạch máu | |
| `healthy` | Không thấy dấu hiệu bất thường | |
| `invalid` | Ảnh không phù hợp | |

**Lời khuyên** (backend trả về trong `advice`):

| Trường hợp | Câu |
|---|---|
| Cần đi khám | Nên đi khám bác sĩ da liễu sớm để được kiểm tra. |
| Ảnh không phù hợp | Hãy chụp lại rõ vùng da cần xem, đủ sáng và không bị mờ. |
| Còn lại | Nếu vùng da thay đổi hoặc bạn lo lắng, hãy đi khám. |

**Thông báo lỗi** (backend trả về trong `detail`):

| Lúc | Câu |
|---|---|
| Đăng nhập | Sai tên đăng nhập hoặc mật khẩu. |
| Đăng ký | Tên đăng nhập cần từ 3 đến 30 ký tự. |
| Đăng ký | Mật khẩu cần ít nhất 8 ký tự. |
| Đăng ký | Mật khẩu quá dài. |
| Đăng ký | Tên đăng nhập đã có người dùng. |
| Tải ảnh | Ảnh quá lớn, tối đa 10 MB. |
| Tải ảnh | Không đọc được ảnh. Hãy dùng ảnh JPG, PNG hoặc WEBP. |
| Hết phiên | Bạn cần đăng nhập. |
| Mở kết quả | Không tìm thấy kết quả này. |
| Tài khoản bị khóa | Tài khoản đã bị khóa. Hãy liên hệ quản trị viên. |
| Vào trang admin khi không phải admin | Bạn không có quyền vào phần này. |
| Vết da | Tên vết da cần từ 1 đến 50 ký tự. |
| Vết da | Hãy chọn vị trí trên cơ thể trong danh sách. |
| Vết da | Không tìm thấy vết da này. |
| Gắn vết da | Ảnh không phù hợp nên không gắn vào vết da được. |
| Phiếu PDF | Ảnh không phù hợp nên không xuất phiếu được. |
| Phiếu PDF | Vết da này chưa có ảnh nào. |
| Bài kiến thức | Bài viết cần có tiêu đề, nội dung và nguồn tham khảo. |
| Bài kiến thức | Không tìm thấy bài viết này. |
| Quản lý người dùng | Không tìm thấy người dùng này. |

Các câu chữ khác được phép viết thêm, miễn là ngắn, tự nhiên và đúng quy tắc ở mục 3.

## 7. Dữ liệu từ backend

| API | Dùng cho | Tình trạng |
|---|---|---|
| `POST /api/signup`, `/api/login`, `/api/logout`, `GET /api/me` | Tài khoản | Đã có |
| `POST /api/predictions` | Kiểm tra ảnh, tự lưu | Đã có, đang dùng model mô phỏng |
| `GET /api/predictions`, `GET` và `DELETE /api/predictions/{id}` | Lịch sử, kết quả, xóa | Đã có |
| `GET /api/predictions/{id}/image` | Ảnh, chỉ chủ ảnh xem được | Đã có |
| `GET /api/predictions/{id}/pdf`, `GET /api/lesions/{id}/pdf` | Phiếu PDF | Đã có, trình bày đơn giản |
| `PUT /api/predictions/{id}/lesion` | Gắn hoặc bỏ gắn vết da | Đã có |
| `GET /api/body-parts`, `/api/lesions` (xem, tạo, sửa, xóa) | Vết da | Đã có |
| `GET /api/predictions?lesion_id=...` | Các ảnh của một vết da | Đã có |
| `/api/articles` (ai cũng đọc được, admin thêm, sửa, xóa) | Bài kiến thức | Đã có |
| `/api/admin/users`, `/api/admin/users/{id}/locked`, `/api/admin/stats` | Trang quản trị | Đã có |

Một kết quả thật từ API, đã rút gọn danh sách nhãn và số lẻ. Số trong đây do model mô phỏng sinh ra:

```json
{
  "id": 1,
  "label": "melanoma",
  "name": "Ung thư hắc tố",
  "confidence": 0.491,
  "advice": "Nên đi khám bác sĩ da liễu sớm để được kiểm tra.",
  "see_doctor": true,
  "probabilities": [
    { "label": "melanoma", "name": "Ung thư hắc tố", "value": 0.491 },
    { "label": "healthy", "name": "Không thấy dấu hiệu bất thường", "value": 0.478 },
    { "label": "basal cell carcinoma", "name": "Ung thư biểu mô tế bào đáy", "value": 0.023 }
  ],
  "model_name": "mô phỏng",
  "created_at": "2026-12-30T09:03:01+00:00",
  "image_url": "/api/predictions/1/image",
  "lesion_id": null,
  "lesion_name": null
}
```

`probabilities` luôn có đủ 10 nhãn, xếp từ cao xuống thấp. `created_at` là giờ UTC, giao diện đổi sang giờ Việt Nam.

**Các đối tượng khác:**

| Đối tượng | Các trường |
|---|---|
| Vết da trong danh sách | `name`, `body_part`, `image_count`, `latest_at`, `image_url` (hai trường cuối trống nếu chưa có ảnh) |
| Bài kiến thức | `title`, `content` (chữ thường, không định dạng), `source`, `updated_at` |
| Người dùng (admin xem) | `username`, `created_at`, `locked` |
| Thống kê | `total_users`, `total_predictions`, `by_day` (30 ngày gần nhất có lượt kiểm tra), `by_label` |

## 8. Tự do và giới hạn khi thiết kế

**Được tự quyết:** phong cách, màu, font, bố cục, kiểu điều hướng, có chế độ tối hay không.

**Cần giữ:**

- Tên file, tên biến, tên class đặt bằng tiếng Anh. Chữ trên giao diện và comment dùng tiếng Việt.
- Phải code lại được bằng Vue 3 và CSS thường, không cần thư viện hiệu ứng nặng. Không xuất code React.
- Font hiển thị đúng tiếng Việt có dấu, gồm cả chữ như "ặ", "ễ", "ữ".
- Ít kiểu thành phần và dùng lại nhiều, vì code cần gọn và dễ giải thích.
- Màu nền quanh ảnh da nên trung tính để không làm sai cảm nhận về màu da.
- Không dùng ảnh minh họa bệnh nhân hay bác sĩ có sẵn trên mạng. Ảnh da dùng khối giữ chỗ ghi `[ẢNH DA]`.
- Không thêm chức năng ngoài mục 5, ví dụ đăng bài, bình luận, chat, đặt lịch khám, thông báo, vai trò bác sĩ, bản đồ vùng ảnh model chú ý.

**Dễ tiếp cận:**

- Tương phản chữ đạt WCAG AA: 4,5:1 với chữ thường, 3:1 với chữ lớn.
- Vùng bấm tối thiểu 44 px, không tràn ngang ở 375 px.
- Dùng được bằng bàn phím, có viền focus rõ, mỗi trường nhập có nhãn hiển thị.

## 9. Tự kiểm tra trước khi giao

- [ ] Đủ các màn hình 5.1 đến 5.13, ở 375 px và 1440 px
- [ ] Có trạng thái trống, đang tải, lỗi như mô tả
- [ ] Màn hình Kết quả có đủ 5 trường hợp
- [ ] Câu thống nhất có ở 4 nơi: kiểm tra ảnh, kết quả, phiếu PDF, giới thiệu
- [ ] Không có chỗ nào viết như một chẩn đoán, không có dấu tích xanh cho `healthy`
- [ ] Không có số liệu bịa, tên dự án tự đặt hay nút không có chức năng
- [ ] Có `design/DESIGN.md` với biến CSS và danh sách thành phần

## 10. Điểm chưa chốt

Nếu cần quyết định các điểm này, hãy ghi giả định vào `design/DESIGN.md`:

- Tên dự án và logo.
- Admin có dùng được phần kiểm tra ảnh như người dùng hay không. Hiện giả định là không.
- Khách có đọc được phần Kiến thức mà không cần đăng nhập hay không. Hiện giả định là có.
