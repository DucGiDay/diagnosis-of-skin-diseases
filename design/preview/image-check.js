const find = selector => document.querySelector(selector)
const menu = find('#menu')
const setMenu = open => menu.setAttribute('aria-expanded', open)
menu.onclick = () => setMenu(menu.getAttribute('aria-expanded') === 'false')
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    setMenu(false)
    menu.focus()
  }
})

// Các nét đồng tâm trang trí ở chân thanh điều hướng.
const contours = find('.contours')
for (let index = 0; index < 28; index++) {
  const line = document.createElementNS(contours.namespaceURI, 'path')
  line.setAttribute('d', 'M-50 80C66 64 99 276 340 36')
  line.setAttribute('transform', 'translate(0 ' + index * 7 + ') rotate(' + (index * .62 - 12) + ' 130 160)')
  contours.append(line)
}

const dropZone = find('.drop')
const alertText = find('[role="alert"]')
const fileInput = find('#file')
const cameraInput = find('#snapshot')
const initial = find('#initial')
const selected = find('#selected')

// Ảnh chỉ được xem trước trong trình duyệt. Màn kết quả dùng dữ liệu mẫu.
function showPreview(image) {
  initial.hidden = Boolean(image)
  selected.hidden = !image
  dropZone.classList.toggle('ready', Boolean(image))
  find('.photo').replaceChildren(image || '[ẢNH DA]')
  alertText.hidden = true
}
function showError(message) {
  alertText.textContent = message
  alertText.hidden = false
}
function preview(file) {
  if (!file) return
  if (file.size > 10 * 1024 * 1024) return showError('Ảnh quá lớn, tối đa 10 MB.')
  const invalid = 'Không đọc được ảnh. Hãy dùng ảnh JPG, PNG hoặc WEBP.'
  if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) return showError(invalid)
  const image = new Image()
  image.alt = 'Ảnh đã chọn'
  image.onload = () => {
    URL.revokeObjectURL(image.src)
    showPreview(image)
    find('#submit').focus()
  }
  image.onerror = () => {
    URL.revokeObjectURL(image.src)
    showError(invalid)
  }
  image.src = URL.createObjectURL(file)
}
for (const input of [fileInput, cameraInput]) {
  input.onchange = () => {
    preview(input.files[0])
    input.value = ''
  }
}
dropZone.onclick = event => {
  if (!initial.hidden && !event.target.closest('button,input')) fileInput.click()
}
find('#choose').onclick = () => fileInput.click()
find('#capture').onclick = () => cameraInput.click()
find('#replace').onclick = () => {
  showPreview(null)
  find('#choose').focus()
}
find('#submit').onclick = () => { location.href = '../result.html' }
dropZone.ondragover = event => {
  event.preventDefault()
  dropZone.classList.add('dragging')
}
dropZone.ondragleave = () => dropZone.classList.remove('dragging')
dropZone.ondrop = event => {
  event.preventDefault()
  dropZone.classList.remove('dragging')
  preview(event.dataTransfer.files[0])
}
