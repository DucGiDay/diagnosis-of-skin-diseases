# Đưa web lên mạng

Web chạy trên một máy AWS EC2. Cloudflare Tunnel tạo link HTTPS trỏ vào máy đó, nhờ vậy máy chủ không phải mở cổng web ra ngoài. Kiểm tra với tài liệu AWS và Cloudflare ngày 31/12/2026.

```
Trình duyệt → link HTTPS của Cloudflare → cloudflared → FastAPI (cổng 8000) → SQLite, model
                                          └─────────── cùng một máy EC2 ───────────┘
                                                             ↓
                                              Supabase Storage (ảnh)
```

Lệnh trong khung `powershell` chạy trên **máy của mình**, lệnh trong khung `bash` chạy trên **máy chủ**. Thay `1.2.3.4` bằng địa chỉ IP thật của máy chủ.

## Ảnh và database lưu ở đâu

| Dữ liệu | Nằm ở |
|---|---|
| Ảnh người dùng tải lên | Supabase Storage, bucket riêng tư `skin-images` |
| `app.db` (database), `skin_model.onnx` (model), `secret.key` (khóa ký cookie) | `~/skinsight/backend/data/` trên máy EC2 |

- **Xem ảnh luôn đi qua web:** web kiểm tra đúng chủ ảnh rồi mới lấy ảnh từ Supabase. Không có link công khai nào tới ảnh.
- **Khóa Supabase chỉ nằm trên máy chủ**, trong file `backend/.env`. Ai có khóa này thì xem và xóa được mọi ảnh.
- **Supabase không thay được máy EC2:** hàm chạy trên Supabase chỉ có 256 MB RAM, còn model cần khoảng 1,6 GB.
- Không khai Supabase thì ảnh nằm trong `backend/data/images`, dùng khi chạy trên laptop không có mạng.

## Chi phí

Gói Free của AWS không trừ tiền thật. Tài khoản mới có 100 USD credit và hết hạn sau **6 tháng**, hoặc sớm hơn nếu dùng hết credit. Lúc đó tài khoản bị đóng, web ngừng chạy.

| Khoản | Giá ở Singapore |
|---|---|
| Máy `m7i-flex.large` | 0,12 USD mỗi giờ, chỉ tính khi máy bật |
| Ổ đĩa 20 GB | khoảng 2 USD mỗi tháng, tính cả khi máy tắt |
| Địa chỉ IP | khoảng 0,005 USD mỗi giờ khi máy bật |

Bật liên tục thì 100 USD dùng được khoảng một tháng, nên **tắt máy khi không dùng**.

## Bước 1. Tài khoản AWS

1. Tạo tài khoản ở [aws.amazon.com](https://aws.amazon.com/free/), chọn gói **Free**. AWS sẽ yêu cầu thẻ để xác minh.
2. Mở **Billing and Cost Management**, xem số credit và ngày hết hạn. Ngày hết hạn phải **sau ngày bảo vệ**.

Nếu đã có tài khoản từ trước thì xem đang ở gói nào. Gói **Paid** sẽ trừ tiền thật khi hết credit.

## Bước 2. Tạo kho ảnh Supabase

1. Đăng ký ở [supabase.com](https://supabase.com), tạo project gói **Free**, vùng **Singapore**. Gói này cho 1 GB ảnh.
2. Vào **Storage → New bucket**, đặt tên đúng là `skin-images`. **Không bật Public bucket.**
3. Vào **Settings → API Keys**, tạo hoặc chép **Secret key** (bắt đầu bằng `sb_secret_`). Địa chỉ project có dạng `https://abcdefgh.supabase.co`.

Thử ngay trên máy mình trước khi đưa lên mạng. Tạo file `backend/.env` với hai dòng, file này không vào git:

```
SUPABASE_URL=https://abcdefgh.supabase.co
SUPABASE_KEY=sb_secret_...
```

```powershell
cd backend
```

```powershell
.venv\Scripts\python -m uvicorn main:app --env-file .env
```

Tải một ảnh lên web, rồi mở bucket `skin-images` trên Supabase: phải thấy một file `.jpg` mới. Các kết quả cũ sẽ không hiện ảnh, vì ảnh của chúng vẫn nằm trên máy; chạy lại không có `--env-file` thì thấy.

**Project Free bị tạm dừng nếu 7 ngày ít hoạt động.** Supabase tính theo hoạt động của database, nên chỉ dùng kho ảnh vẫn có thể bị dừng. Lúc đó web báo "Không kết nối được kho ảnh". Sửa `.env` mà chưa chạy lại web cũng báo câu này. Vào trang Supabase bấm khôi phục, ảnh vẫn còn.

## Bước 3. Tạo máy EC2

Góc trên bên phải chọn vùng **Asia Pacific (Singapore)**, vào **EC2 → Launch instance**:

| Mục | Chọn |
|---|---|
| Name | `skinsight` |
| Application and OS Images | **Ubuntu**, bản **Ubuntu Server 24.04 LTS**, 64-bit (x86) |
| Instance type | **m7i-flex.large** |
| Key pair | **Create new key pair**, đặt tên `skinsight`, loại ED25519, định dạng `.pem` |
| Network settings | Tích **Allow SSH traffic from**, chọn **My IP**. Không tích HTTP và HTTPS |
| Configure storage | **20 GiB**, gp3. Bấm **Advanced**, mở ổ đĩa ra, chọn **Encrypted: Yes** |

Bấm **Launch instance**. Vào **Instances**, đợi trạng thái **Running** rồi chép **Public IPv4 address**.

File `skinsight.pem` là chìa khóa vào máy chủ, chỉ tải được một lần. Không gửi cho ai, không đưa lên git.

## Bước 4. Chép web và model lên máy chủ

Cất khóa vào thư mục riêng, chỉ làm một lần:

```powershell
New-Item -ItemType Directory -Force $HOME\.ssh; Move-Item $HOME\Downloads\skinsight.pem $HOME\.ssh\
```

Đứng ở thư mục gốc của project, đóng gói code. Lệnh này bỏ qua `backend/data` và `backend/.env`, nên dữ liệu và khóa trên máy mình không bị đưa lên:

```powershell
npm --prefix frontend run build
```

```powershell
tar -czf ..\skinsight.tgz --exclude=data --exclude=.env --exclude=.venv --exclude=__pycache__ --exclude=.pytest_cache articles backend deploy frontend/dist
```

Tạo thư mục trên máy chủ. Lần đầu kết nối sẽ có câu hỏi, gõ `yes`:

```powershell
ssh -i $HOME\.ssh\skinsight.pem ubuntu@1.2.3.4 "mkdir -p skinsight/backend/data"
```

Chép code, rồi chép model. Model nặng 1,2 GB nên sẽ lâu, tùy tốc độ tải lên của mạng:

```powershell
scp -i $HOME\.ssh\skinsight.pem ..\skinsight.tgz ubuntu@1.2.3.4:
```

```powershell
scp -i $HOME\.ssh\skinsight.pem backend\data\skin_model.onnx ubuntu@1.2.3.4:skinsight/backend/data/
```

## Bước 5. Cài và chạy web

Vào máy chủ:

```powershell
ssh -i $HOME\.ssh\skinsight.pem ubuntu@1.2.3.4
```

Từ đây gõ lệnh trên máy chủ. File model phải đúng **1214606545** byte:

```bash
ls -l ~/skinsight/backend/data/skin_model.onnx
```

Tạo file khai Supabase, dán hai dòng giống ở bước 2, bấm Ctrl + O, Enter, Ctrl + X để lưu và thoát:

```bash
nano ~/skinsight/backend/.env
```

```bash
chmod 600 ~/skinsight/backend/.env
```

Cài web:

```bash
tar -xzf ~/skinsight.tgz -C ~/skinsight && bash ~/skinsight/deploy/setup.sh
```

Tạo tài khoản quản trị, rồi đăng 8 bài kiến thức. Đặt mật khẩu mạnh vì web này ai có link cũng vào được:

```bash
cd ~/skinsight/backend && .venv/bin/python create_admin.py ten_dang_nhap
```

```bash
.venv/bin/python add_articles.py
```

## Bước 6. Lấy link

```bash
journalctl -u skinsight-tunnel | grep -o 'https://[a-z0-9]*-[a-z0-9-]*\.trycloudflare\.com' | tail -1
```

Mở link trên điện thoại, dùng 4G để chắc là vào được từ mạng khác, rồi thử lần lượt:

- [ ] Đăng ký, đăng nhập.
- [ ] Tải `demo/melanoma_ISIC_9489971.jpg` lên: ung thư hắc tố khoảng 68%, có lời khuyên đi khám.
- [ ] Bấm **Chụp ảnh** trên điện thoại.
- [ ] Mở bucket trên Supabase, thấy ảnh vừa tải lên.
- [ ] Tạo vết da, thêm ảnh, xem lại lịch sử.
- [ ] Xuất phiếu PDF: đọc được tiếng Việt, có dòng `Mô hình: DermFM-Zero`.
- [ ] Đăng nhập admin, xem thống kê và bài kiến thức.

## Khóa link theo email

Mặc định ai có link cũng mở được web. Muốn chỉ một số email vào được thì chạy lệnh dưới đây, thay bằng email thật, nhiều email thì cách nhau bằng dấu phẩy. Người vào phải nhập mã gửi về email. Chạy xong sẽ có link mới, lấy lại như bước 6.

```bash
sudo sed -i 's|:8000.*|:8000 --allowed-mail email1@example.com,email2@example.com|' /etc/systemd/system/skinsight-tunnel.service && sudo systemctl daemon-reload && sudo systemctl restart skinsight-tunnel
```

## Đo tốc độ trên EC2 để đưa vào báo cáo

```bash
cd ~/skinsight/backend && .venv/bin/python -c "
import time, model
from PIL import Image
image = Image.new('RGB', (800, 800))
model.predict(image)
start = time.time()
for _ in range(5): model.predict(image)
print(model.MODEL_NAME, round((time.time() - start) / 5, 2), 'giây mỗi ảnh')"
```

RAM web đang dùng nằm ở dòng `Memory`:

```bash
systemctl status skinsight --no-pager
```

## Tắt và bật máy

**Hẹn giờ tự tắt để khỏi quên.** Chạy ngay sau mỗi lần bật máy, máy sẽ tự Stop sau 3 giờ (180 phút):

```bash
sudo shutdown -h +180
```

Cần dùng lâu hơn thì hủy hẹn giờ, rồi đặt lại nếu muốn:

```bash
sudo shutdown -c
```

- **Tắt bằng tay:** EC2 → Instances → chọn máy → **Instance state → Stop instance**. Dữ liệu vẫn còn.
- **Bật lại:** **Start instance**. Web tự chạy, nhưng **IP và link đều đổi**. Chép IP mới rồi lấy link như bước 6.
- **Không bấm Terminate:** lệnh này xóa máy cùng toàn bộ database.

**Trước giờ bảo vệ:** bật máy sớm 30 phút, **không hẹn giờ tự tắt**, mở trang Supabase xem project có bị dừng không, lấy link, thử một ảnh. Chuẩn bị sẵn bản chạy trên laptop phòng khi mất mạng.

## Sao lưu

Chỉ cần sao lưu database, ảnh đã ở Supabase. Làm sau mỗi lần có dữ liệu cần giữ, và trước khi tài khoản AWS hết hạn. Tạm dừng web để database không thay đổi lúc đang chép:

```bash
sudo systemctl stop skinsight && tar -czf ~/backup.tgz --exclude=skin_model.onnx -C ~/skinsight/backend data; sudo systemctl start skinsight
```

Chép về máy mình, để ngoài thư mục project vì trong đó có dữ liệu người dùng:

```powershell
scp -i $HOME\.ssh\skinsight.pem ubuntu@1.2.3.4:backup.tgz $HOME\Documents\
```

## Cập nhật code

Đóng gói và chép `skinsight.tgz` lên như bước 4 (không cần chép lại model), rồi chạy lại lệnh giải nén và `setup.sh` ở bước 5. Dữ liệu và link giữ nguyên.

## Link cố định (không bắt buộc)

Cần có tên miền. Công dân Việt Nam từ 18 đến 23 tuổi được miễn phí tên miền `id.vn` trong 3 năm, áp dụng từ 1/1/2027 ([Thông tư 149/2026/TT-BTC](https://doanhnhan.baophapluat.vn/ten-mien-vn-mien-phi-3-nam-mo-rong-co-hoi-hien-dien-so-cho-doanh-nghiep.html)). Chưa thử dùng `id.vn` với Cloudflare.

1. Thêm tên miền vào [Cloudflare](https://dash.cloudflare.com) (gói Free), rồi đổi nameserver ở nơi đăng ký tên miền theo hướng dẫn trên màn hình.
2. Vào **Networking → Tunnels → Create a tunnel**, đặt tên `skinsight`, chọn Debian, chép lệnh cài có token và chạy trên máy chủ. Token là bí mật, không gửi cho ai.
3. Mở tunnel vừa tạo, tab **Routes → Add route → Published application**, chọn tên miền, Service URL là `http://localhost:8000`.
4. Tắt link tạm: `sudo systemctl disable --now skinsight-tunnel`

## Khi gặp lỗi

| Hiện tượng | Cách xử lý |
|---|---|
| `ssh` báo `Connection timed out` | IP máy chủ đã đổi, hoặc mạng nhà đổi IP. Vào **Security group → Edit inbound rules**, chọn lại **My IP** |
| `Could not get lock` khi chạy `setup.sh` | Ubuntu đang tự cập nhật, đợi vài phút rồi chạy lại |
| Link báo lỗi 502 hoặc 530 | Web hoặc tunnel chưa chạy. Xem `journalctl -u skinsight -n 50` |
| Kết quả ghi "mô phỏng" | Thiếu file model hoặc chép sau khi web đã chạy. Kiểm tra file rồi `sudo systemctl restart skinsight` |
| "Không kết nối được kho ảnh" | Project Supabase bị tạm dừng, sai khóa, sai tên bucket, hoặc vừa sửa `.env` mà chưa `sudo systemctl restart skinsight`. Xem `journalctl -u skinsight -n 20` |
| Không thấy link ở bước 6 | Đợi 10 giây rồi chạy lại. Vẫn không có thì xem `journalctl -u skinsight-tunnel -n 50` |

## Nguồn

- AWS: [gói Free](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html), [máy EC2 được dùng](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-free-tier-usage.html), [mã hóa ổ đĩa](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption.html), [tắt máy bằng lệnh](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Using_ChangingInstanceInitiatedShutdownBehavior.html)
- Supabase: [bảng giá](https://supabase.com/pricing), [khóa API](https://supabase.com/docs/guides/api/api-keys), [khi nào project bị dừng](https://supabase.com/docs/guides/platform/free-project-pausing), [giới hạn của hàm](https://supabase.com/docs/guides/functions/limits)
- Cloudflare: [link tạm](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/do-more-with-tunnels/trycloudflare/), [link cố định](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/get-started/create-remote-tunnel/)
