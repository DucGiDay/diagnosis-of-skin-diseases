const find = selector => document.querySelector(selector)
const menu = find('#menu')
const menuOpen = () => menu.getAttribute('aria-expanded') === 'true'
const setMenu = open => menu.setAttribute('aria-expanded', String(open))
menu.onclick = () => setMenu(!menuOpen())
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menuOpen()) {
    setMenu(false)
    menu.focus()
  }
})
for (const type of ['click', 'focusin']) {
  document.addEventListener(type, event => {
    if (menuOpen() && !event.target.closest('header')) setMenu(false)
  })
}
matchMedia('(max-width: 960px)').onchange = () => setMenu(false)
find('#examples').onclick = () => find('dialog').showModal()

const drop = find('.drop')
const fileInput = find('#file')
const cameraInput = find('#snapshot')
const error = find('[role=alert]')
const initial = find('#initial')
const selected = find('#selected')
const processing = find('#processing')
let pending = null

function showError(message) {
  showPreview(null)
  error.textContent = message
  error.hidden = false
}

function showPreview(image) {
  initial.hidden = Boolean(image)
  selected.hidden = !image
  drop.classList.toggle('ready', Boolean(image))
  find('.photo').replaceChildren(...(image ? [image] : []))
  error.hidden = true
  find(image ? '#submit' : '#choose').focus({ preventScroll: true })
}

// Only the latest file may update the preview, even during rapid drops.
async function preview(file) {
  if (!file || !processing.hidden) return
  pending = null
  const invalid = 'Không đọc được ảnh. Hãy dùng ảnh JPG, PNG hoặc WEBP.'
  if (file.size > 10 * 1024 * 1024) return showError('Ảnh quá lớn, tối đa 10 MB.')
  if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) return showError(invalid)
  pending = file
  const image = new Image()
  image.alt = 'Ảnh vùng da đã chọn'
  image.src = URL.createObjectURL(file)
  try {
    await image.decode()
    if (pending === file) showPreview(image)
  } catch {
    if (pending === file) showError(invalid)
  } finally {
    URL.revokeObjectURL(image.src)
    if (pending === file) pending = null
  }
}

for (const input of [fileInput, cameraInput]) {
  input.onchange = () => {
    preview(input.files[0])
    input.value = ''
  }
}
find('#choose').onclick = () => fileInput.click()
find('#capture').onclick = () => cameraInput.click()
drop.onclick = event => {
  if (!initial.hidden && !event.target.closest('button,input')) fileInput.click()
}
find('#replace').onclick = () => {
  pending = null
  showPreview(null)
}
drop.ondragover = event => {
  event.preventDefault()
  if (processing.hidden) drop.classList.add('dragging')
}
drop.ondragleave = event => {
  if (!drop.contains(event.relatedTarget)) drop.classList.remove('dragging')
}
drop.ondrop = event => {
  event.preventDefault()
  drop.classList.remove('dragging')
  preview(event.dataTransfer.files[0])
}

// This design prototype never submits or stores the selected image.
function setProcessing(active) {
  find('#selected .actions').hidden = active
  processing.hidden = !active
}
find('#submit').onclick = () => {
  pending = null
  error.hidden = true
  setProcessing(true)
  setTimeout(() => { location.href = '../result.html' }, 1200)
}
window.addEventListener('pageshow', () => setProcessing(false))
