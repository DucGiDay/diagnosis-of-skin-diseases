// Mỗi màn có một URL độc lập. Phần tử đầu tiên là trạng thái mặc định.
const loadingStates = {loading:'Đang tải', error:'Lỗi kết nối'}
const results = {close:'Hai nhãn sát nhau', doctor:'Cần đi khám', other:'Dấu hiệu khác', healthy:'Không thấy bất thường', invalid:'Ảnh không phù hợp'}
const screens = {
  'image-check':['Kiểm tra ảnh', {start:'Chưa chọn ảnh', ready:'Đã chọn ảnh', busy:'Đang xử lý', large:'Ảnh quá lớn', format:'Sai định dạng', error:'Lỗi xử lý'}],
  'result':['Kết quả', {...results, attach:'Gắn vào vết da', create:'Tạo vết da mới', remove:'Xác nhận xóa', missing:'Không tìm thấy', ...loadingStates}],
  'history':['Lịch sử', {list:'Có kết quả', empty:'Chưa kiểm tra', none:'Không khớp bộ lọc', ...loadingStates}],
  'skin-spots':['Vết da của tôi', {list:'Có vết da', create:'Tạo vết da mới', empty:'Chưa có vết da', ...loadingStates}],
  'spot-details':['Chi tiết vết da', {compare:'So sánh ảnh', single:'Một ảnh', empty:'Chưa có ảnh', edit:'Sửa vết da', remove:'Xác nhận xóa', ...loadingStates}],
  'report':['Phiếu PDF', {single:'Một ảnh', multiple:'Nhiều ảnh'}],
  'about':['Giới thiệu', {guest:'Khách', user:'Đã đăng nhập'}],
  'articles':['Kiến thức', {guest:'Khách', user:'Đã đăng nhập', empty:'Chưa có bài', ...loadingStates}],
  'article':['Đọc bài', {guest:'Khách', user:'Đã đăng nhập', ...loadingStates}],
  'login':['Đăng nhập', {start:'Ban đầu', busy:'Đang gửi', wrong:'Sai thông tin', locked:'Đã khóa', admin:'Quản trị viên'}],
  'register':['Đăng ký', {start:'Ban đầu', busy:'Đang gửi', short:'Độ dài tên', password:'Mật khẩu ngắn', long:'Mật khẩu dài', taken:'Tên đã tồn tại'}],
  'admin-statistics':['Thống kê', {list:'Dữ liệu mẫu', empty:'Chưa có dữ liệu', ...loadingStates}],
  'admin-users':['Người dùng', {list:'Dữ liệu mẫu', lock:'Xác nhận khóa', none:'Không tìm thấy', ...loadingStates}],
  'admin-articles':['Bài kiến thức', {list:'Danh sách bài', empty:'Chưa có bài', remove:'Xác nhận xóa', ...loadingStates}],
  'article-editor':['Biên tập bài', {create:'Thêm bài', edit:'Sửa bài', busy:'Đang lưu', error:'Lỗi khi lưu'}],
  'not-found':['Không tìm thấy trang', {start:'Lỗi 404'}],
  'connection-error':['Mất kết nối', {start:'Không thể kết nối'}],
  'session-expired':['Hết phiên đăng nhập', {start:'Yêu cầu đăng nhập'}]
}
const getDefaultState = page => Object.keys(screens[page][1])[0]
