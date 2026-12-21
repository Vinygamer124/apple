#!/usr/bin/env python3
"""Thu thập ảnh UI iOS 27 (system + App UI) với lọc chính xác -> images/ + manifest.json"""
import argparse, hashlib, io, json, re, time
from pathlib import Path
from urllib.parse import urlparse

import requests
from ddgs import DDGS
from PIL import Image

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
IOS27 = re.compile(r"\bios\s*[-_ ]?27\b|\bios27\b|\bios_27\b", re.I)
# mọi phiên bản iOS khác (1-26, 28+): iOS 17, iOS 18.2, iOS 26...
OTHER_IOS = re.compile(r"\bios\s*[-_ ]?(?!27\b)(\d{1,2})(?:\.\d+)?\b|\bios(?!27)\d{2}\b", re.I)


def to_int(v, default=0):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return default


def domain(url):
    h = urlparse(url or "").netloc.lower()
    return h[4:] if h.startswith("www.") else h


def match_domain(url, domains):
    d = domain(url)
    return any(d == x or d.endswith("." + x) for x in domains)


def ahash(img, size=8):
    g = img.convert("L").resize((size, size))
    px = list(g.getdata())
    avg = sum(px) / len(px)
    return int("".join("1" if p > avg else "0" for p in px), 2)


def similar(a, b, thr=5):
    return bin(a ^ b).count("1") <= thr


def meta_ok(r, cfg, trusted_only):
    """Lọc bằng metadata: tiêu đề + URL trang + URL ảnh."""
    title = (r.get("title") or "")
    page, img = r.get("url") or "", r.get("image") or ""
    blob = f"{title} {page} {img}".lower()
    if match_domain(page, cfg["blocked_domains"]) or match_domain(img, cfg["blocked_domains"]):
        return False
    if any(w in blob for w in cfg["bad_words"]):
        return False
    # phải nhắc rõ iOS 27 ở tiêu đề hoặc URL
    if not IOS27.search(blob):
        return False
    # không được nhắc phiên bản iOS khác (loại ảnh iOS 17, so sánh 26 vs 27...)
    if OTHER_IOS.search(blob):
        return False
    if trusted_only and not match_domain(page, cfg["trusted_domains"]):
        return False
    return True


def page_ok(page_url, cfg):
    """Mở trang nguồn, kiểm tra nội dung thực sự nói về iOS 27."""
    try:
        r = requests.get(page_url, headers=HEADERS, timeout=12)
        if r.status_code != 200:
            return False
        txt = r.text[:400000].lower()
        n27 = len(IOS27.findall(txt))
        nother = len(OTHER_IOS.findall(txt))
        return n27 >= 3 and n27 >= nother
    except Exception:
        # không mở được trang: chỉ chấp nhận nếu là nguồn uy tín
        return match_domain(page_url, cfg["trusted_domains"])


def download(url):
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()
    return Image.open(io.BytesIO(r.content)), r.content


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=30)
    ap.add_argument("--out", default="images")
    ap.add_argument("--min-width", type=int, default=600)
    ap.add_argument("--config", default="queries.json")
    ap.add_argument("--trusted-only", action="store_true", help="chỉ lấy từ trang uy tín (Apple, 9to5Mac, MacRumors...)")
    ap.add_argument("--no-verify", action="store_true", help="bỏ bước mở trang nguồn để kiểm tra")
    a = ap.parse_args()

    cfg = json.loads(Path(a.config).read_text(encoding="utf-8"))
    out = Path(a.out)
    out.mkdir(exist_ok=True)

    seen, hashes, manifest = set(), [], []
    counters = {}

    def run_query(q, category, limit):
        got = 0
        try:
            results = DDGS().images(q, max_results=60, size="Large")
        except Exception as e:
            print("  ! search lỗi:", e)
            time.sleep(3)
            return 0
        # nguồn uy tín lên trước
        results.sort(key=lambda r: 0 if match_domain(r.get("url"), cfg["trusted_domains"]) else 1)
        for r in results:
            if got >= limit or len(manifest) >= a.count:
                break
            url = r.get("image")
            if not url or url in seen:
                continue
            seen.add(url)
            rw = to_int(r.get("width"), 9999)  # ddgs có thể trả về chuỗi
            if rw < a.min_width:
                continue
            if not meta_ok(r, cfg, a.trusted_only):
                continue
            if not a.no_verify and not page_ok(r.get("url") or "", cfg):
                continue
            try:
                img, raw = download(url)
                w, h = img.size
                if w < a.min_width or h < a.min_width // 2:
                    continue
                hh = ahash(img)
                if any(similar(hh, x) for x in hashes):
                    continue
                hashes.append(hh)
                counters[category] = counters.get(category, 0) + 1
                folder = out / category
                folder.mkdir(exist_ok=True)
                name = f"ios27_{category}_{counters[category]:02d}.jpg"
                img.convert("RGB").save(folder / name, "JPEG", quality=92)
                manifest.append({
                    "file": f"{category}/{name}", "category": category, "query": q,
                    "width": w, "height": h, "title": r.get("title"),
                    "source_page": r.get("url"), "image_url": url,
                    "trusted": match_domain(r.get("url"), cfg["trusted_domains"]),
                    "sha256": hashlib.sha256(raw).hexdigest()[:16],
                })
                got += 1
                print(f"  ✅ [{category}] {len(manifest):02d}/{a.count} {name} ({w}x{h}) {domain(r.get('url'))}")
            except Exception:
                continue
        return got

    # Vòng 1: theo nhóm có hạn mức (đảm bảo có cả system lẫn App UI)
    for g in cfg["groups"]:
        quota = round(g["quota"] * a.count / sum(x["quota"] for x in cfg["groups"]))
        print(f"\n=== {g['category']} (mục tiêu {quota}) ===")
        for q in g["queries"]:
            have = counters.get(g["category"], 0)
            if have >= quota or len(manifest) >= a.count:
                break
            print(f"🔎 {q}")
            run_query(q, g["category"], min(4, quota - have))

    # Vòng 2: bù cho đủ số lượng
    if len(manifest) < a.count:
        print("\n=== Bù ảnh còn thiếu ===")
        for g in cfg["groups"]:
            for q in g["queries"]:
                if len(manifest) >= a.count:
                    break
                print(f"🔎 {q}")
                run_query(q, g["category"], 3)

    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nXong: {len(manifest)}/{a.count} ảnh -> {out}/")
    for c, n in counters.items():
        print(f"  - {c}: {n}")
    if len(manifest) < a.count:
        print("⚠️ Chưa đủ ảnh: thêm từ khoá vào queries.json hoặc bỏ --trusted-only.")


if __name__ == "__main__":
    main()
