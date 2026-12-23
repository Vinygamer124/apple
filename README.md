# Tìm kiếm ảnh thông minh

## Chạy trên GitHub
Tab **Actions → Tìm kiếm ảnh thông minh → Run workflow**, rồi nhập:

| Ô | Ví dụ |
|---|---|
| Số ảnh cần collect | `50` |
| Từ khoá | `mèo mướp \| tabby cat` |
| Từ khoá tiêu cực | `hoạt hình, cartoon, đồ chơi, toy` |
| Độ chặt | `normal` |

Kết quả nằm trong `images/<từ-khoá>/` và trong Artifacts. Số ảnh thu được hiện ở trang Summary của lần chạy.
Chạy lại cùng từ khoá sẽ thay thư mục cũ.

## Chạy trên máy
```bash
pip install -r requirements.txt
python collect_images.py --keyword "mèo mướp | tabby cat" --negative "cartoon, toy" --count 50
```

## Cách lọc ảnh nhầm
1. Loại ảnh có từ tiêu cực trong tiêu đề hoặc URL.
2. AI (CLIP) xem nội dung ảnh: loại ảnh không giống từ khoá, hoặc giống từ tiêu cực.
3. Loại ảnh nhỏ, lỗi, trùng, gần giống và trang bán ảnh stock.

Ghi từ khoá tiêu cực bằng cả tiếng Việt và tiếng Anh để lọc chữ tốt hơn.
AI vẫn có thể nhầm, nên xem lại ảnh trước khi dùng. Ảnh thuộc bản quyền của chủ sở hữu gốc.
