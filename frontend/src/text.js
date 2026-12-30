// Các câu chữ và cách hiển thị dùng ở nhiều trang.
export const DISCLAIMER =
  'Hệ thống hỗ trợ chẩn đoán, kết quả chỉ mang tính tham khảo và không thay thế chẩn đoán của bác sĩ da liễu.'

export function formatDate(isoDate) {
  return new Date(isoDate).toLocaleString('vi-VN', {
    timeZone: 'Asia/Ho_Chi_Minh',
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

export function formatDay(isoDate) {
  return new Date(isoDate).toLocaleDateString('vi-VN', { timeZone: 'Asia/Ho_Chi_Minh' })
}

export function formatPercent(value) {
  return value < 0.01 ? '<1%' : Math.round(value * 100) + '%'
}

// Dòng chính của một kết quả. Không ghi tên bệnh như một kết luận.
export function resultTitle(result) {
  if (result.label === 'healthy') return 'Không thấy dấu hiệu bất thường trong ảnh'
  if (result.label === 'invalid') return 'Ảnh không phù hợp'
  return 'Dấu hiệu gợi ý: ' + result.name
}
