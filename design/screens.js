// Mỗi màn có một URL độc lập. Phần tử đầu tiên là trạng thái mặc định.
const loadStates = {loading:'Đang tải', error:'Lỗi kết nối'}
const results = {close:'Hai nhãn sát nhau', doctor:'Cần đi khám', other:'Dấu hiệu khác', healthy:'Không thấy bất thường', invalid:'Ảnh không phù hợp'}
const screens = {
  'kiem-tra-anh':['Kiểm tra ảnh', {start:'Chưa chọn ảnh', ready:'Đã chọn ảnh', busy:'Đang xử lý', large:'Ảnh quá lớn', format:'Sai định dạng', error:'Lỗi xử lý'}],
  'ket-qua':['Kết quả', {...results, attach:'Gắn vào vết da', create:'Tạo vết da mới', remove:'Xác nhận xóa', missing:'Không tìm thấy', ...loadStates}],
  'lich-su':['Lịch sử', {list:'Có kết quả', empty:'Chưa kiểm tra', none:'Không khớp bộ lọc', ...loadStates}],
  'vet-da':['Vết da của tôi', {list:'Có vết da', create:'Tạo vết da mới', empty:'Chưa có vết da', ...loadStates}],
  'chi-tiet':['Chi tiết vết da', {compare:'So sánh ảnh', single:'Một ảnh', empty:'Chưa có ảnh', edit:'Sửa vết da', remove:'Xác nhận xóa', ...loadStates}],
  'phieu':['Phiếu PDF', {single:'Một ảnh', multiple:'Nhiều ảnh'}],
  'gioi-thieu':['Giới thiệu', {guest:'Khách', user:'Đã đăng nhập'}],
  'kien-thuc':['Kiến thức', {guest:'Khách', user:'Đã đăng nhập', empty:'Chưa có bài', ...loadStates}],
  'bai-viet':['Đọc bài', {guest:'Khách', user:'Đã đăng nhập', ...loadStates}],
  'dang-nhap':['Đăng nhập', {start:'Ban đầu', busy:'Đang gửi', wrong:'Sai thông tin', locked:'Đã khóa', admin:'Quản trị viên'}],
  'dang-ky':['Đăng ký', {start:'Ban đầu', busy:'Đang gửi', short:'Độ dài tên', password:'Mật khẩu ngắn', long:'Mật khẩu dài', taken:'Tên đã tồn tại'}],
  'thong-ke':['Thống kê', {list:'Dữ liệu mẫu', empty:'Chưa có dữ liệu', ...loadStates}],
  'nguoi-dung':['Người dùng', {list:'Dữ liệu mẫu', lock:'Xác nhận khóa', none:'Không tìm thấy', ...loadStates}],
  'bai-kien-thuc':['Bài kiến thức', {list:'Danh sách bài', empty:'Chưa có bài', remove:'Xác nhận xóa', ...loadStates}],
  'bien-tap':['Biên tập bài', {create:'Thêm bài', edit:'Sửa bài', busy:'Đang lưu', error:'Lỗi khi lưu'}],
  'khong-tim-thay':['Không tìm thấy trang', {start:'Lỗi 404'}],
  'mat-ket-noi':['Mất kết nối', {start:'Không thể kết nối'}],
  'het-phien':['Hết phiên đăng nhập', {start:'Yêu cầu đăng nhập'}]
}
const first = page => Object.keys(screens[page][1])[0]
