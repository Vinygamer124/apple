# iOS 27 UI Collector

Tự động tìm & tải **30 ảnh giao diện iOS 27** từ web để đưa cho AI làm tham chiếu thiết kế UI.

## Cách 1: Chạy trên GitHub (không cần cài gì)
1. Push project lên repo.
2. Vào tab **Actions → Collect iOS 27 UI images → Run workflow**.
3. Ảnh được commit vào `images/` (hoặc tải ở mục *Artifacts*).

## Cách 2: Chạy local / Codespace
```bash
pip install -r requirements.txt
python collect_images.py --count 30
```

## Tuỳ chỉnh
- Thêm/bớt từ khoá trong `queries.txt`
- `--min-width 800` để lọc ảnh nhỏ
- `images/manifest.json` lưu nguồn từng ảnh

Script tự loại ảnh nhỏ, trùng và gần giống nhau.
Ảnh thuộc bản quyền chủ sở hữu gốc, chỉ dùng làm tham khảo cá nhân.
