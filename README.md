# iOS 27 UI Collector

Tự động tìm & tải **30 ảnh giao diện iOS 27** (10 system UI + 20 App UI) để đưa cho AI làm tham chiếu thiết kế.

## Chạy
```bash
pip install -r requirements.txt
python collect_images.py --count 30                 # mặc định
python collect_images.py --trusted-only             # chỉ Apple/9to5Mac/MacRumors/The Verge...
python collect_images.py --min-width 800            # lọc ảnh nhỏ hơn
```
Hoặc: tab **Actions → Collect iOS 27 UI images → Run workflow**.

## Cách lọc chính xác
1. Tiêu đề / URL trang / URL ảnh **phải có "iOS 27"**.
2. **Loại** nếu nhắc phiên bản iOS khác (iOS 17, 18, 26...) hay bài so sánh.
3. Mở trang nguồn, kiểm tra nội dung nhắc iOS 27 nhiều hơn các bản khác.
4. Loại từ khoá rác (wallpaper, android, theme, stock...) và domain bán hàng/stock.
5. Ưu tiên nguồn uy tín; loại ảnh nhỏ, trùng, gần giống.
6. Chia nhóm: `images/system/` và `images/apps/` (Messages, Safari, Photos, Camera, Settings, Maps...).

Tuỳ chỉnh nhóm, hạn mức, domain trong `queries.json`. Nguồn từng ảnh nằm trong `images/manifest.json`.
Ảnh thuộc bản quyền chủ sở hữu gốc, chỉ dùng tham khảo cá nhân.
