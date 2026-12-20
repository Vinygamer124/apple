// Tải toàn bộ file Figma: JSON đầy đủ, ảnh nền (image fills) và ảnh mọi frame cấp cao nhất.
import fs from "node:fs";
import path from "node:path";

const token = process.env.FIGMA_TOKEN;
const key = process.env.FIGMA_FILE_KEY;
const FORMAT = (process.env.EXPORT_FORMAT || "png").toLowerCase(); // png | svg | pdf | jpg
const SCALE = process.env.EXPORT_SCALE || "1";
if (!token || !key) { console.error("Thiếu FIGMA_TOKEN hoặc FIGMA_FILE_KEY"); process.exit(1); }

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function api(p) {
  for (let i = 0; i < 6; i++) {
    const r = await fetch("https://api.figma.com/v1" + p, { headers: { "X-Figma-Token": token } });
    if (r.status === 429) {
      const wait = (parseInt(r.headers.get("retry-after") || "30", 10) + 1) * 1000;
      console.log("Bị giới hạn tốc độ, chờ", wait / 1000, "giây");
      await sleep(Math.min(wait, 120000));
      continue;
    }
    if (!r.ok) throw new Error(`${r.status} ${p} ${(await r.text()).slice(0, 200)}`);
    return r.json();
  }
  throw new Error("Quá số lần thử: " + p);
}
const safe = (s) => String(s).replace(/[^\p{L}\p{N}]+/gu, "_").replace(/^_+|_+$/g, "").slice(0, 60) || "x";

fs.mkdirSync("figma/raw", { recursive: true });
let file;
if (fs.existsSync("figma/raw/file.json")) file = JSON.parse(fs.readFileSync("figma/raw/file.json", "utf8"));
else { file = await api(`/files/${key}`); fs.writeFileSync("figma/raw/file.json", JSON.stringify(file)); }

const out = "figma/export";
fs.mkdirSync(out, { recursive: true });

// 1) Ảnh nền dùng trong file
try {
  const { meta } = await api(`/files/${key}/images`);
  const dir = path.join(out, "image-fills");
  fs.mkdirSync(dir, { recursive: true });
  let n = 0;
  for (const [ref, url] of Object.entries(meta?.images || {})) {
    const r = await fetch(url);
    if (!r.ok) continue;
    const ct = r.headers.get("content-type") || "";
    const ext = ct.includes("jpeg") ? "jpg" : ct.includes("svg") ? "svg" : ct.includes("webp") ? "webp" : "png";
    fs.writeFileSync(path.join(dir, `${ref}.${ext}`), Buffer.from(await r.arrayBuffer()));
    n++;
  }
  console.log("Ảnh nền:", n);
} catch (e) { console.log("Bỏ qua image fills:", String(e.message).slice(0, 120)); }

// 2) Danh sách frame cấp cao nhất của mỗi trang
const targets = [];
for (const page of file.document.children || []) {
  for (const n of page.children || []) {
    if (n.type === "SECTION") (n.children || []).forEach((c) => targets.push({ page: page.name, node: c }));
    else targets.push({ page: page.name, node: n });
  }
}
const ok = ["FRAME", "COMPONENT", "COMPONENT_SET", "INSTANCE", "GROUP"];
const list = targets.filter((t) => ok.includes(t.node.type));
console.log("Số frame cần export:", list.length, "| định dạng:", FORMAT, "| scale:", SCALE);

const manifest = [];
const BATCH = 10;
for (let i = 0; i < list.length; i += BATCH) {
  const batch = list.slice(i, i + BATCH);
  const ids = batch.map((t) => t.node.id).join(",");
  const scaleQ = FORMAT === "svg" || FORMAT === "pdf" ? "" : `&scale=${SCALE}`;
  let res;
  try { res = await api(`/images/${key}?ids=${encodeURIComponent(ids)}&format=${FORMAT}${scaleQ}`); }
  catch (e) { console.log("Lỗi batch", i, String(e.message).slice(0, 120)); continue; }
  await Promise.all(batch.map(async (t) => {
    const url = res.images?.[t.node.id];
    if (!url) { manifest.push({ ...meta(t), file: null }); return; }
    try {
      const r = await fetch(url);
      if (!r.ok) throw new Error(r.status);
      const dir = path.join(out, "frames", safe(t.page));
      fs.mkdirSync(dir, { recursive: true });
      const f = path.join(dir, `${safe(t.node.name)}__${t.node.id.replace(/[:;]/g, "-")}.${FORMAT}`);
      fs.writeFileSync(f, Buffer.from(await r.arrayBuffer()));
      manifest.push({ ...meta(t), file: f });
    } catch { manifest.push({ ...meta(t), file: null }); }
  }));
  console.log(`Đã xử lý ${Math.min(i + BATCH, list.length)}/${list.length}`);
}
function meta(t) { return { page: t.page, id: t.node.id, name: t.node.name, type: t.node.type }; }
fs.writeFileSync(path.join(out, "manifest.json"), JSON.stringify(manifest, null, 1));
console.log("Thành công:", manifest.filter((m) => m.file).length, "| bỏ qua (quá lớn/lỗi):", manifest.filter((m) => !m.file).length);
