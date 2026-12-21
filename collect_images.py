#!/usr/bin/env python3
"""Thu thập ảnh UI iOS 27 từ web -> images/ + manifest.json"""
import argparse, hashlib, io, json, time
from pathlib import Path

import requests
from ddgs import DDGS
from PIL import Image

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}


def ahash(img, size=8):
    """Perceptual hash đơn giản để loại ảnh gần giống nhau."""
    g = img.convert("L").resize((size, size))
    px = list(g.getdata())
    avg = sum(px) / len(px)
    return int("".join("1" if p > avg else "0" for p in px), 2)


def similar(a, b, thr=5):
    return bin(a ^ b).count("1") <= thr


def download(url):
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()
    return Image.open(io.BytesIO(r.content)), r.content


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=30)
    ap.add_argument("--out", default="images")
    ap.add_argument("--min-width", type=int, default=600)
    ap.add_argument("--queries", default="queries.txt")
    a = ap.parse_args()

    out = Path(a.out)
    out.mkdir(exist_ok=True)
    queries = [q.strip() for q in Path(a.queries).read_text(encoding="utf-8").splitlines() if q.strip()]

    seen_urls, hashes, manifest = set(), [], []

    for q in queries:
        if len(manifest) >= a.count:
            break
        print(f"\n🔎 {q}")
        try:
            results = DDGS().images(q, max_results=40, size="Large")
        except Exception as e:
            print("  ! search lỗi:", e)
            time.sleep(3)
            continue

        for r in results:
            if len(manifest) >= a.count:
                break
            url = r.get("image")
            if not url or url in seen_urls:
                continue
            seen_urls.add(url)
            try:
                img, raw = download(url)
                w, h = img.size
                if w < a.min_width or h < a.min_width // 2:
                    continue
                h_ = ahash(img)
                if any(similar(h_, x) for x in hashes):
                    continue
                hashes.append(h_)
                idx = len(manifest) + 1
                name = f"ios27_{idx:02d}.jpg"
                img.convert("RGB").save(out / name, "JPEG", quality=92)
                manifest.append({
                    "file": name, "width": w, "height": h, "query": q,
                    "title": r.get("title"), "source_page": r.get("url"), "image_url": url,
                    "sha256": hashlib.sha256(raw).hexdigest()[:16],
                })
                print(f"  ✅ {idx:02d}/{a.count} {name} ({w}x{h})")
            except Exception:
                continue

    (Path(a.out) / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nXong: {len(manifest)}/{a.count} ảnh -> {out}/")
    if len(manifest) < a.count:
        print("⚠️ Chưa đủ ảnh, hãy thêm từ khoá vào queries.txt rồi chạy lại.")


if __name__ == "__main__":
    main()
