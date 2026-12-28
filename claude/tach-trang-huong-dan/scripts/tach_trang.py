#!/usr/bin/env python3
"""Cắt PDF có trang dài (nhiều trang sách ghép dọc) thành từng trang, không nén lại ảnh.
Dùng: tach_trang.py FILE.pdf... [-o THƯ_MỤC] [--parts N]
--parts N: chia đều mỗi trang dài thành N phần (khi tự dò sai)."""
import argparse, os, subprocess, tempfile
import numpy as np
from PIL import Image
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

Image.MAX_IMAGE_PIXELS = None
WIDTH = 620

def render(src, num):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "p")
        subprocess.run(["pdftoppm", "-f", str(num), "-l", str(num), "-cropbox", "-singlefile",
                        "-scale-to-x", str(WIDTH), "-scale-to-y", "-1", "-png", src, out], check=True)
        return np.array(Image.open(out + ".png").convert("L"), dtype=float)

def by_lines(a):
    """Dò đường kẻ đen mảnh ngang hết trang, rồi dựng lưới theo khoảng cách phổ biến nhất."""
    H = len(a)
    runs = []
    for y in np.where((a < 200).mean(axis=1) > 0.9)[0]:
        if runs and y - runs[-1][1] <= 1: runs[-1][1] = y
        else: runs.append([y, y])
    lines = [int(s) for s, e in runs if e - s <= 3]
    gaps = [b - x for x, b in zip(lines, lines[1:]) if b - x > WIDTH * 0.3]
    if len(gaps) < 3: return None
    P = float(np.median(gaps))
    if sum(abs(g - P) <= 3 for g in gaps) < 0.6 * len(gaps): return None
    anchor = next(x for x, b in zip(lines, lines[1:]) if abs(b - x - P) <= 3)
    cuts = [anchor]
    for step in (P, -P):
        y = anchor
        while 0 < y + step < H:
            near = [l for l in lines if abs(l - y - step) <= 3]
            y = near[0] if near else y + step
            cuts.append(y)
    return [0] + sorted(c for c in cuts if 0.3 * P < c < H - 0.3 * P) + [H]

def by_equal(a):
    """Không có đường kẻ: tìm số phần chia đều mà mọi mép cắt đều trùng chỗ ảnh đổi đột ngột."""
    H = len(a)
    edge = np.abs(np.diff(a, axis=0)).mean(axis=1)
    scores = {}
    for n in range(2, int(H / (WIDTH * 0.4)) + 1):
        v = [edge[max(0, round(i * H / n) - 3):round(i * H / n) + 3].max() for i in range(1, n)]
        scores[n] = float(np.percentile(v, 25))
    if not scores or max(scores.values()) < 5: return None
    n = max(k for k, s in scores.items() if s >= 0.7 * max(scores.values()))
    return [i * H / n for i in range(n + 1)]

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="+")
    ap.add_argument("-o", "--out", default=".")
    ap.add_argument("--parts", type=int)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    for src in args.files:
        name = os.path.splitext(os.path.basename(src))[0]
        total = len(PdfReader(src).pages)
        w, notes = PdfWriter(), []
        for num in range(1, total + 1):
            a = render(src, num)
            H = len(a)
            cuts, how = [0, H], "giữ nguyên"
            if H / WIDTH >= 2:
                if args.parts:
                    cuts, how = [i * H / args.parts for i in range(args.parts + 1)], "--parts"
                elif (c := by_lines(a)): cuts, how = c, "đường kẻ"
                elif (c := by_equal(a)): cuts, how = c, "chia đều (ước đoán)"
                else: how = "KHÔNG DÒ ĐƯỢC, hãy dùng --parts"
            for top, bot in zip(cuts, cuts[1:]):
                w.append(PdfReader(src), pages=(num - 1, num))
                p = w.pages[-1]
                b = p.cropbox
                x0, x1, y1, hh = float(b.left), float(b.right), float(b.top), float(b.height)
                box = RectangleObject((x0, y1 - bot / H * hh, x1, y1 - top / H * hh))
                p.mediabox = box
                p.cropbox = box
            notes.append(f"trang {num}: {len(cuts) - 1} phần, {how}")
        if len(w.pages) == total:
            print(f"{name}: không cắt ({'; '.join(notes)})")
            continue
        w.compress_identical_objects()
        dst = os.path.join(args.out, f"{name}_tach_trang.pdf")
        w.write(dst)
        print(f"{name}: {len(w.pages)} trang -> {dst} ({'; '.join(notes)})")

if __name__ == "__main__":
    main()
