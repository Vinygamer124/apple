# ios-ui-android

Thư viện Jetpack Compose phong cách iOS, token lấy tự động từ Figma bằng GitHub Actions.

## Cài đặt (một lần)

1. Tạo repo GitHub mới, đẩy toàn bộ thư mục này lên.
2. Figma → Settings → Security → **Personal access tokens** → tạo token, bật quyền `File content: Read` (thêm `Variables: Read` nếu có gói Enterprise).
3. Lấy **file key** từ link Figma: `figma.com/design/<FILE_KEY>/Tên-file`.
4. Repo → Settings → Secrets and variables → Actions → New repository secret:
   - `FIGMA_TOKEN`
   - `FIGMA_FILE_KEY`
5. Tab Actions → **Figma Sync & Package** → Run workflow.

## Workflow làm gì

1. `scripts/figma-fetch.mjs` — gọi Figma REST API, lưu `figma/raw/file.json`, Variables (nếu có quyền), và export mọi node tên `icon/...` thành SVG vào `figma/assets/`.
2. `scripts/figma-to-kotlin.mjs` — trích màu, kiểu chữ, bo góc, biến số → `figma/tokens.json` và `FigmaTokens.kt`.
3. Gradle build `ios-ui` ra file AAR.
4. Commit token mới về repo, upload artifact `ios-ui-package` (AAR + tokens + SVG). Nhập `release_tag` để tạo GitHub Release.

## Token từ bộ kit Apple iOS 27

`IosTheme.kt` đã map sang tên style của bộ kit: `colorsBlue` (accent), `backgroundsPrimary`, `labelsPrimary`, `headlineRegular`, `bodyRegular`, `largeTitleEmphasized`... Màu không có trong Figma (nền grouped, nhãn phụ, bản tối) dùng giá trị iOS mặc định. Mọi token khác truy cập qua `FigmaTokens.colors["..."]` và `FigmaTokens.typography["..."]`.

## Dùng thư viện

```kotlin
IosTheme {
    IosButton("Tiếp tục", onClick = { })
    IosSwitch(checked, { checked = it })
}
```

## Lưu ý

- Không dùng font SF Pro trên Android (giấy phép Apple). Dùng Inter hoặc font hệ thống.
- Không sao chép nguyên asset Apple; chỉ lấy token từ file Figma của bạn.

## Tải cả dự án Figma

Tab Actions → **Figma Export All** → Run workflow (chọn png/svg/pdf/jpg và scale). Kết quả là artifact `figma-project` gồm:

- `figma/raw/file.json` — toàn bộ cấu trúc file (mọi node, style, component)
- `figma/export/frames/<trang>/` — ảnh mọi frame cấp cao nhất
- `figma/export/image-fills/` — ảnh nền đã dùng trong file
- `figma/export/manifest.json` — danh sách frame, frame nào quá lớn bị bỏ qua
- `figma/assets/` — icon SVG (node tên `icon/...`)

REST API không xuất được file `.fig` gốc. Muốn file `.fig`, mở file trong Figma bản máy tính hoặc web, chọn menu File → Save local copy.
