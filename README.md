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

## Quy ước đặt tên trong Figma

- Fill style / Variable màu: `accent`, `background`, `groupedBackground`, `label`, `secondaryLabel`, `fill`, `separator`. Bản tối thêm hậu tố `Dark` (vd `labelDark`). Nếu dùng Variables nhiều mode thì tên sẽ thành `label` + tên mode (vd `labelLight`, `labelDark`), hãy đặt mode là `Light` / `Dark` hoặc sửa `IosTheme.kt` cho khớp.
- Text style: `largeTitle`, `title`, `headline`, `body`, `footnote`.
- Icon: component/frame tên `icon/ten-icon`.
- Token nào không có trong Figma sẽ dùng giá trị iOS mặc định trong `IosTheme.kt`.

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
