const $ = selector => document.querySelector(selector)
const page = location.pathname.split('/').pop().split('.')[0]
const query = new URLSearchParams(location.search)
const state = Object.hasOwn(screens[page][1], query.get('s')) ? query.get('s') : getDefaultState(page)
const user = state==='user' || query.has('user')
const roles = {
  guest:['about','articles'],
  user:['image-check','history','skin-spots','articles','about'],
  admin:['admin-statistics','admin-users','admin-articles']
}
const activePage = {'result':'image-check','spot-details':'skin-spots','article':'articles','article-editor':'admin-articles'}[page] || page
const paths = {
  menu:'M3 6h18M3 12h18M3 18h18',
  exit:'M10 4H4v16h6m6-13 5 5-5 5m-7-5h12',
  info:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 11v5m0-9v.3',
}
const icon = key => `<svg aria-hidden="true" class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linejoin="round" stroke-linecap="round"><path d="${paths[key]}"/></svg>`
const escapeText = value => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const note = 'Hệ thống hỗ trợ chẩn đoán, kết quả chỉ mang tính tham khảo và không thay thế chẩn đoán của bác sĩ da liễu.'
const notice = (message=note, className='notice') => `<div class="${className}" role="note">${icon('info')}<span>${message}</span></div>`
const link = (path,label,className='btn primary',iconName='') => `<a class="${className}" href="${path}">${iconName?icon(iconName):''}${label}</a>`
const back = (path,label) => link(path,label,'link back')
const heading = (title=screens[page][0],actions='') => `<div class="heading"><h1>${title}</h1>${actions}</div>`
const photo = '<div class="photo">[ẢNH DA]</div>'
const spin = '<span class="spinner" aria-hidden="true"></span>'
function render(body,role='user',className=''){
  const home = roles[role]?.[0]
  const nav = roles[role]?.map(key=>{
    const suffix = role==='user' && roles.guest.includes(key)?'?s=user':''
    return `<a href="${key}.html${suffix}" ${activePage===key?'aria-current="page"':''}>${screens[key][0]}</a>`
  }).join('')
  document.body.innerHTML=(home?`<header><div class="top">
    <a class="brand" href="${home}.html">[TÊN DỰ ÁN]</a>
    <button class="link toggle" aria-expanded="false" aria-controls="nav account">${icon('menu')} Danh mục</button>
    <nav class="nav" id="nav" aria-label="Điều hướng chính">${nav}</nav>
    <div class="row account" id="account">${role==='guest'?link('login.html','Đăng nhập','link')+link('register.html','Đăng ký'):link('about.html','Đăng xuất','link exit','exit')}</div>
  </div></header>`:'')+`<main class="${className}">${body}</main><dialog aria-labelledby="dialogTitle"></dialog>`
  if(home) $('.toggle').onclick = e=>e.currentTarget.setAttribute('aria-expanded',$('.top').classList.toggle('open'))
  report()
}
function report(current=state){
  if(parent!==window) parent.postMessage({page,state:current,path:page+'.html'+location.search},'*')
}
function empty(title,description='',action=''){
  return `<section class="card empty stack center" role="status"><h2>${title}</h2>${description?'<p>'+description+'</p>':''}${action}</section>`
}
function renderLoadState(){
  if(state==='loading')return `<div class="card row empty" role="status">${spin} Đang tải…</div>`
  if(state==='error')return empty('Không thể tải dữ liệu','Hãy kiểm tra kết nối và thử lại.',link(page+'.html'+(user?'?s=user':''),'Thử lại'))
  return ''
}
function modal(title,fields,confirmLabel,callback,danger=false){
  const dialog=$('dialog')
  dialog.innerHTML=`<form class="stack"><h2 id="dialogTitle">${title}</h2>${fields}
    <div class="row"><button type="submit" class="btn ${danger?'danger':'primary'}">${confirmLabel}</button><button type="button" class="btn" id="cancel" ${danger?'autofocus':''}>Hủy</button></div></form>`
  $('#cancel').onclick=()=>dialog.close()
  dialog.querySelector('form').onsubmit=e=>{e.preventDefault();dialog.close();callback(new FormData(e.target))}
  dialog.showModal()
}
const labels = ['Ung thư hắc tố','Ung thư biểu mô tế bào đáy','Ung thư biểu mô tế bào vảy','Dày sừng quang hóa','Nốt ruồi','Dày sừng lành tính','U xơ da','Tổn thương mạch máu','Không thấy dấu hiệu bất thường','Ảnh không phù hợp']
const positions = ['Đầu và mặt','Cổ','Ngực','Bụng','Lưng','Tay trái','Tay phải','Chân trái','Chân phải','Khác']
const spots = [['Nốt ở vai trái','Tay trái'],['Nốt ở lưng','Lưng']]
function spotForm(callback,spot){
  modal(spot?'Sửa vết da':'Tạo vết da mới',`<label>Tên vết da<input name="name" required pattern=".*\\S.*" placeholder="Ví dụ Nốt ở vai trái" value="${escapeText(spot?.[0]||'')}"></label>
    <label>Vị trí trên cơ thể<select name="position" required><option value="">Chọn vị trí</option>${positions.map(p=>`<option ${spot?.[1]===p?'selected':''}>${p}</option>`).join('')}</select></label>`,
    spot?'Lưu thay đổi':'Tạo vết da',data=>callback([data.get('name').trim(),data.get('position')]))
}
const sample = 'Dữ liệu mẫu'
const simulated = 'Kết quả mô phỏng, chưa dùng model thật'
const date = '30/12/2026, 16:03'
const cases = {
  close:[0,8,1], doctor:[0,4,6], other:[4,5,6], healthy:[8,4,6], invalid:[9]
}
const suggestion = key => key==='healthy'?labels[8]+' trong ảnh':key==='invalid'?labels[9]:'Dấu hiệu gợi ý: '+labels[cases[key][0]]
const confidence = key => key==='close'?'49%':'[Mức tin cậy]'
const articles=['[TIÊU ĐỀ BÀI VIẾT 1]','[TIÊU ĐỀ BÀI VIẾT 2]','[TIÊU ĐỀ BÀI VIẾT 3]']

