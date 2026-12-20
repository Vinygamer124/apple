// Lấy file Figma (+ variables nếu có quyền) và export icon SVG.
import fs from "node:fs";
import path from "node:path";

const token = process.env.FIGMA_TOKEN;
const key = process.env.FIGMA_FILE_KEY;
if (!token || !key) {
  console.error("Thiếu secret FIGMA_TOKEN hoặc FIGMA_FILE_KEY");
  process.exit(1);
}

const api = async (p) => {
  const r = await fetch("https://api.figma.com/v1" + p, { headers: { "X-Figma-Token": token } });
  if (!r.ok) throw new Error(`${r.status} ${p} ${(await r.text()).slice(0, 300)}`);
  return r.json();
};

fs.mkdirSync("figma/raw", { recursive: true });

const file = await api(`/files/${key}`);
fs.writeFileSync("figma/raw/file.json", JSON.stringify(file));
console.log("File:", file.name, "| cập nhật:", file.lastModified);

try {
  const vars = await api(`/files/${key}/variables/local`);
  fs.writeFileSync("figma/raw/variables.json", JSON.stringify(vars));
  console.log("Đã lấy Variables");
} catch (e) {
  fs.rmSync("figma/raw/variables.json", { force: true });
  console.log("Bỏ qua Variables (cần gói Enterprise):", String(e.message).slice(0, 120));
}

// Export node tên bắt đầu bằng "icon/" thành SVG
const icons = [];
(function walk(n) {
  if (/^icon\//i.test(n.name || "") && ["COMPONENT", "FRAME", "INSTANCE"].includes(n.type)) icons.push(n);
  (n.children || []).forEach(walk);
})(file.document);

if (icons.length) {
  fs.mkdirSync("figma/assets", { recursive: true });
  for (let i = 0; i < icons.length; i += 100) {
    const batch = icons.slice(i, i + 100);
    const ids = batch.map((n) => n.id).join(",");
    const res = await api(`/images/${key}?ids=${encodeURIComponent(ids)}&format=svg`);
    for (const n of batch) {
      const url = res.images?.[n.id];
      if (!url) continue;
      const svg = await (await fetch(url)).text();
      const name = n.name.replace(/^icon\//i, "").replace(/[^\w-]+/g, "_").toLowerCase();
      fs.writeFileSync(path.join("figma/assets", name + ".svg"), svg);
    }
  }
  console.log("Đã export", icons.length, "icon SVG");
}
