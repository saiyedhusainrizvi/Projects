"""Doodle Bot solver : image -> [S,R,L,...,F]"""
import sys
import cv2
import numpy as np

ARENA_CM = 250.0


def find_dots(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    ranges = {
        'R': [((0, 120, 120), (10, 255, 255)), ((170, 120, 120), (180, 255, 255))],
        'G': [((40, 80, 80), (85, 255, 255))],
        'B': [((100, 80, 80), (130, 255, 255))],
    }
    dots = []
    for label, rng_list in ranges.items():
        mask = np.zeros(hsv.shape[:2], np.uint8)
        for lo, hi in rng_list:
            mask |= cv2.inRange(hsv, np.array(lo), np.array(hi))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for c in cnts:
            if cv2.contourArea(c) < 20:
                continue
            M = cv2.moments(c)
            dots.append((label, M['m10'] / M['m00'], M['m01'] / M['m00']))
    return dots


def line_mask(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, m = cv2.threshold(gray, 100, 255, cv2.THRESH_BINARY_INV)
    return cv2.dilate(m, np.ones((5, 5), np.uint8))


def connected(mask, p, q, samples=15):
    hits = 0
    for t in np.linspace(0.2, 0.8, samples):
        x = int(p[0] + t * (q[0] - p[0]))
        y = int(p[1] + t * (q[1] - p[1]))
        if mask[y, x] > 0:
            hits += 1
    return hits / samples > 0.9


def order_dots(dots, mask, tol=10):
    labels = [d[0] for d in dots]
    pts = [(d[1], d[2]) for d in dots]
    if labels.count('R') != 1 or labels.count('G') != 1:
        raise RuntimeError(
            f"Need exactly 1 red and 1 green dot, found "
            f"{labels.count('R')} red, {labels.count('G')} green")
    cur, end = labels.index('R'), labels.index('G')
    order = [cur]
    while cur != end:
        cands = []
        for j, p in enumerate(pts):
            if j in order:
                continue
            if (abs(p[0] - pts[cur][0]) < tol or abs(p[1] - pts[cur][1]) < tol) \
               and connected(mask, pts[cur], p):
                cands.append((np.hypot(p[0] - pts[cur][0], p[1] - pts[cur][1]), j))
        if not cands:
            raise RuntimeError(f"Path broken at dot {pts[cur]}")
        cur = min(cands)[1]
        order.append(cur)
    if len(order) != len(pts):
        print(f"Warning: used {len(order)} of {len(pts)} dots", file=sys.stderr)
    return [pts[i] for i in order]


def get_turns(path):
    turns = ['S']
    for a, b, c in zip(path, path[1:], path[2:]):
        d1 = (b[0] - a[0], b[1] - a[1])
        d2 = (c[0] - b[0], c[1] - b[1])
        cross = d1[0] * d2[1] - d1[1] * d2[0]   # image y points down
        if cross > 0:
            turns.append('R')
        elif cross < 0:
            turns.append('L')
        else:
            raise RuntimeError(f"No 90-degree turn at {b}")
    turns.append('F')
    return turns


def solve(filename):
    img = cv2.imread(filename)
    if img is None:
        raise FileNotFoundError(filename)
    path = order_dots(find_dots(img), line_mask(img))
    seg_px = min(np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path, path[1:]))
    seg_cm = seg_px * ARENA_CM / img.shape[1]
    print(f"Segment length: {seg_cm:.1f} cm", file=sys.stderr)
    return "[" + ",".join(get_turns(path)) + "]"


if __name__ == "__main__":
    print(solve(sys.argv[1] if len(sys.argv) > 1 else "pattern1.png"))