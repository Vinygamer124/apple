#!/usr/bin/env python3
"""Tìm và thu thập ảnh theo từ khoá, lọc nhầm bằng chữ và bằng AI (CLIP)."""
import argparse, hashlib, io, json, os, re, shutil, time, unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import unquote, urlparse

import requests
from PIL import Image, ImageOps

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
MAX_BYTES = 20 * 1024 * 1024
# ngưỡng: (độ khớp tối thiểu với từ khoá, từ khoá phải hơn từ tiêu cực bao nhiêu)
LEVELS = {"loose": (0.18, 0.0), "normal": (0.21, 0.01), "strict": (0.24, 0.025)}


def norm(text):
    text = unicodedata.normalize("NFC", unquote(text or "")).lower()
    return " ".join(re.sub(r"[\W_]+", " ", text).split())


def split_terms(text, sep=r"[,;\n]"):
    return [t.strip() for t in re.split(sep, text or "") if t.strip()]


def has_term(blob, term):
    term = norm(term)
    return bool(term) and f" {term} " in f" {blob} "


def domain(url):
    h = urlparse(url or "").netloc.lower()
    return h[4:] if h.startswith("www.") else h


def blocked(url, domains):
    d = domain(url)
    return any(d == x or d.endswith("." + x) for x in domains)


def slug(text):
    return norm(text).replace(" ", "-")[:40] or "images"


def dhash(img):
    px = list(img.convert("L").resize((9, 8)).getdata())
    return sum(1 << i for i, (r, c) in enumerate((r, c) for r in range(8) for c in range(8))
               if px[r * 9 + c] > px[r * 9 + c + 1])


class SmartFilter:
    """Chấm ảnh bằng CLIP. Bộ mã hoá chữ đa ngôn ngữ nên gõ tiếng Việt được."""

    def __init__(self, positives, negatives, level):
        from sentence_transformers import SentenceTransformer
        self.img_model = SentenceTransformer("clip-ViT-B-32")
        txt = SentenceTransformer("sentence-transformers/clip-ViT-B-32-multilingual-v1")
        self.pos = txt.encode(positives, normalize_embeddings=True)
        self.neg = txt.encode(negatives, normalize_embeddings=True) if negatives else None
        self.negatives = negatives
        self.min_score, self.margin = LEVELS[level]

    def check(self, img):
        """Trả về (đạt?, điểm, lý do)."""
        v = self.img_model.encode([img], normalize_embeddings=True)[0]
        score = float((self.pos @ v).max())
        if score < self.min_score:
            return False, score, "AI: không giống từ khoá"
        if self.neg is not None:
            sims = self.neg @ v
            if float(sims.max()) > score - self.margin:
                return False, score, f"AI: giống '{self.negatives[int(sims.argmax())]}'"
        return True, score, ""


def search(queries, cfg):
    """Sinh lần lượt kết quả từ nhiều biến thể từ khoá và khu vực."""
    from ddgs import DDGS
    for region in cfg["regions"]:
        for template in cfg["variants"]:
            for q in queries:
                query = template.format(q=q)
                print(f"🔎 {query} ({region})", flush=True)
                try:
                    results = DDGS().images(query, region=region, safesearch="moderate", max_results=100)
                except Exception as e:
                    print("  ! search lỗi:", e)
                    time.sleep(3)
                    continue
                yield query, results
                time.sleep(1)


def download(item, min_width):
    try:
        with requests.get(item["image"], headers=HEADERS, timeout=15, stream=True) as r:
            r.raise_for_status()
            raw = r.raw.read(MAX_BYTES + 1, decode_content=True)
        if len(raw) > MAX_BYTES:
            return item, None, raw, "file quá lớn"
        img = ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert("RGBA")
        if img.width < min_width or img.height < min_width // 2:
            return item, None, raw, "ảnh nhỏ"
        bg = Image.new("RGBA", img.size, "white")
        return item, Image.alpha_composite(bg, img).convert("RGB"), raw, ""
    except Exception:
        return item, None, b"", "tải lỗi"


def collect(keyword, negative, count, out, cfg, min_width=600, level="normal", smart=None):
    positives = split_terms(keyword, r"\|")
    negatives = split_terms(negative)
    folder = Path(out) / slug(positives[0])
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)

    seen, hashes, manifest, rejected = set(), [], [], Counter()
    with ThreadPoolExecutor(max_workers=8) as pool:
        for query, results in search(positives, cfg):
            candidates = []
            for r in results:
                url, page = r.get("image"), r.get("url")
                if not url or url in seen:
                    continue
                seen.add(url)
                blob = norm(f"{r.get('title')} {page} {url}")
                if blocked(url, cfg["blocked_domains"]) or blocked(page, cfg["blocked_domains"]):
                    rejected["trang bị chặn"] += 1
                elif any(has_term(blob, n) for n in negatives):
                    rejected["tiêu đề/URL có từ tiêu cực"] += 1
                else:
                    candidates.append(r)

            # tải song song theo lô để không tải thừa quá nhiều
            for i in range(0, len(candidates), 16):
                for item, img, raw, why in pool.map(lambda x: download(x, min_width), candidates[i:i + 16]):
                    if len(manifest) >= count:
                        break
                    if img is None:
                        rejected[why] += 1
                        continue
                    h = dhash(img)
                    if any(bin(h ^ x).count("1") <= 5 for x in hashes):
                        rejected["trùng/gần giống"] += 1
                        continue
                    score = None
                    if smart:
                        ok, score, why = smart.check(img)
                        if not ok:
                            rejected[why] += 1
                            continue
                    hashes.append(h)
                    name = f"{folder.name}_{len(manifest) + 1:03d}.jpg"
                    img.save(folder / name, "JPEG", quality=92)
                    manifest.append({
                        "file": name, "query": query, "width": img.width, "height": img.height,
                        "score": None if score is None else round(score, 3),
                        "title": item.get("title"), "source_page": item.get("url"),
                        "image_url": item.get("image"), "sha256": hashlib.sha256(raw).hexdigest()[:16],
                    })
                    print(f"  ✅ {len(manifest)}/{count} {name} ({img.width}x{img.height}) {domain(item.get('url'))}", flush=True)
                if len(manifest) >= count:
                    break
            if len(manifest) >= count:
                break

    (folder / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return folder, manifest, rejected


def report(keyword, negative, count, folder, manifest, rejected):
    lines = [f"## Đã thu thập {len(manifest)}/{count} ảnh",
             f"- Từ khoá: {keyword}", f"- Từ khoá tiêu cực: {negative or '(không có)'}",
             f"- Thư mục: `{folder.as_posix()}`", "", "| Lý do loại | Số ảnh |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in rejected.most_common()]
    if len(manifest) < count:
        lines += ["", "⚠️ Chưa đủ ảnh: thử thêm từ đồng nghĩa tiếng Anh bằng `|`, hoặc chọn mức `loose`."]
    text = "\n".join(lines)
    print("\n" + text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--keyword", required=True, help="từ khoá; thêm từ đồng nghĩa bằng |")
    ap.add_argument("--negative", default="", help="từ khoá tiêu cực, cách nhau bằng dấu phẩy")
    ap.add_argument("--count", type=int, default=30)
    ap.add_argument("--min-width", type=int, default=600)
    ap.add_argument("--level", choices=LEVELS, default="normal")
    ap.add_argument("--out", default="results")
    ap.add_argument("--config", default="config.json")
    ap.add_argument("--no-ai", action="store_true", help="chỉ lọc bằng chữ (nhanh, kém chính xác)")
    a = ap.parse_args()
    if not split_terms(a.keyword, r"\|"):
        ap.error("từ khoá không được để trống")
    if not 1 <= a.count <= 500:
        ap.error("số ảnh phải từ 1 đến 500")

    cfg = json.loads(Path(a.config).read_text(encoding="utf-8"))
    smart = None if a.no_ai else SmartFilter(split_terms(a.keyword, r"\|"), split_terms(a.negative), a.level)
    folder, manifest, rejected = collect(a.keyword, a.negative, a.count, a.out, cfg, a.min_width, a.level, smart)
    report(a.keyword, a.negative, a.count, folder, manifest, rejected)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"folder={folder.as_posix()}\n")
    if not manifest:
        raise SystemExit("Không thu được ảnh nào.")


if __name__ == "__main__":
    main()
