#!/bin/bash
# Cài web trên máy chủ Ubuntu. Chạy: bash deploy/setup.sh
# Chạy lại được nhiều lần, dữ liệu trong backend/data không bị đụng tới.
set -eo pipefail
cd "$(dirname "$0")/.."

# Ubuntu không có sẵn cloudflared nên phải thêm kho của Cloudflare.
sudo mkdir -p --mode=0755 /usr/share/keyrings
curl -fsSL https://pkg.cloudflare.com/cloudflare-main.gpg | sudo tee /usr/share/keyrings/cloudflare-main.gpg > /dev/null
echo "deb [signed-by=/usr/share/keyrings/cloudflare-main.gpg] https://pkg.cloudflare.com/cloudflared any main" | sudo tee /etc/apt/sources.list.d/cloudflared.list > /dev/null
sudo apt-get update
sudo apt-get install -y python3-venv cloudflared

python3 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements.txt

# Chỉ tài khoản ubuntu đọc được database.
mkdir -p backend/data
chmod 700 backend/data

sudo cp deploy/skinsight.service /etc/systemd/system/
# Không ghi đè file tunnel đã có, vì trong đó có thể đã khai email được phép vào.
[ -f /etc/systemd/system/skinsight-tunnel.service ] || sudo cp deploy/skinsight-tunnel.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable skinsight
sudo systemctl restart skinsight
sudo systemctl enable --now skinsight-tunnel
echo "Đã cài xong."
