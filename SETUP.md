# Hướng dẫn cài đặt

## 1. Cài thư viện

```bash
pip install -r requirements.txt
```

## 2. Pexels API (đã có sẵn trong .env)

Không cần làm gì thêm.

## 3. YouTube API (cần làm 1 lần)

### Bước 1 – Tạo project trên Google Cloud
1. Vào https://console.cloud.google.com
2. Tạo project mới (ví dụ: `xe-do-choi-youtube`)
3. Vào **APIs & Services → Library**
4. Tìm `YouTube Data API v3` → **Enable**

### Bước 2 – Tạo OAuth credentials
1. Vào **APIs & Services → Credentials**
2. Click **Create Credentials → OAuth 2.0 Client ID**
3. Application type: **Desktop app**
4. Download file JSON → đổi tên thành `client_secrets.json`
5. Đặt vào thư mục gốc của project (cùng chỗ với `main.py`)

### Bước 3 – Chạy lần đầu
```bash
python main.py
```
Trình duyệt sẽ mở để xác nhận quyền truy cập YouTube.
Token được lưu vào `token.pickle` cho các lần sau.

---

## 4. Thêm nhạc nền (tùy chọn)

Đặt file nhạc vào `music/background.mp3`

Nguồn nhạc miễn phí:
- https://freemusicarchive.org (search "children happy")
- https://pixabay.com/music (search "kids toy")
- https://incompetech.com

---

## 5. Chạy pipeline

```bash
# Full pipeline: tải clip + tạo video + upload YouTube
python main.py

# Chỉ tạo video (không upload)
python main.py --skip-upload

# Giới hạn số clip tải về
python main.py --max-clips 15
```

Video được lưu vào thư mục `output/`.
