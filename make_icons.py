#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《인간인가 AI인가》 — PWA / 스토어 아이콘 생성기.

    python3 make_icons.py

아트: 어두운 남색 바탕 + 반은 인간(파랑)·반은 기계(보라)인 얼굴 실루엣 + 스캔 라인.
출력: icons/ (manifest·maskable·파비콘·애플터치)
      ms-store/icon-1024.png (원본)
      ms-store/listing/app-icon-300x300.png (파트너 센터 스토어 로고)
      ms-store/listing/package-logo-1024.png (MSIX 패키지 로고)
      onestore-assets/icon-512x512.png (원스토어 대표 아이콘)
"""
import pathlib

from PIL import Image, ImageDraw, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "icons"
LISTING = HERE / "ms-store" / "listing"
ONESTORE = HERE / "onestore-assets"

S = 1024
SS = 2
W = S * SS

BG_TOP = (22, 27, 34)      # #161b22
BG_BOTTOM = (8, 11, 16)    # #080b10
BLUE = (88, 166, 255)      # #58a6ff
BLUE_D = (31, 111, 235)
PURPLE = (188, 140, 255)   # #bc8cff
PURPLE_D = (129, 78, 214)
LINE = (110, 231, 249)


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def background(size):
    img = Image.new("RGB", (size, size), BG_BOTTOM)
    d = ImageDraw.Draw(img)
    for y in range(size):
        d.line([(0, y), (size, y)], fill=lerp(BG_TOP, BG_BOTTOM, y / (size - 1)))
    glow = Image.new("L", (size, size), 0)
    gd = ImageDraw.Draw(glow)
    r = int(size * 0.40)
    gd.ellipse([size // 2 - r, int(size * 0.44) - r, size // 2 + r, int(size * 0.44) + r], fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(size * 0.10))
    img.paste(Image.new("RGB", (size, size), (40, 70, 120)), (0, 0), glow)
    return img


def head_mask(size):
    """얼굴 실루엣: 둥근 사각형 머리 + 아래로 좁아지는 턱."""
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    left, right = size * 0.30, size * 0.70
    top, bottom = size * 0.18, size * 0.72
    d.rounded_rectangle([left, top, right, bottom], radius=size * 0.20, fill=255)
    # 턱(아래로 좁아지는 사다리꼴)
    d.polygon([
        (size * 0.355, size * 0.60),
        (size * 0.645, size * 0.60),
        (size * 0.575, size * 0.845),
        (size * 0.425, size * 0.845),
    ], fill=255)
    return m.filter(ImageFilter.GaussianBlur(size * 0.004)).point(lambda v: 255 if v > 128 else 0)


def art(size=S):
    k = size / S
    img = background(size)
    mask = head_mask(size)

    # 왼쪽(인간) 파랑 / 오른쪽(기계) 보라 그라데이션
    def grad(top, bottom):
        g = Image.new("RGB", (size, size), bottom)
        dd = ImageDraw.Draw(g)
        for y in range(size):
            dd.line([(0, y), (size, y)], fill=lerp(top, bottom, y / (size - 1)))
        return g

    left = Image.new("RGB", (size, size), BLUE_D)
    left.paste(grad(BLUE, BLUE_D), (0, 0), mask)
    right = Image.new("RGB", (size, size), PURPLE_D)
    right.paste(grad(PURPLE, PURPLE_D), (0, 0), mask)

    half = Image.new("L", (size, size), 0)
    ImageDraw.Draw(half).rectangle([0, 0, size // 2, size], fill=255)
    img.paste(left, (0, 0), Image.composite(half, Image.new("L", (size, size), 0), mask))
    rev = Image.new("L", (size, size), 0)
    ImageDraw.Draw(rev).rectangle([size // 2, 0, size, size], fill=255)
    img.paste(right, (0, 0), Image.composite(rev, Image.new("L", (size, size), 0), mask))

    d = ImageDraw.Draw(img)

    # 얼굴 안쪽 어두운 눈 영역
    eye_y = size * 0.435
    eye_h = size * 0.075
    d.rounded_rectangle([size * 0.355, eye_y, size * 0.475, eye_y + eye_h], radius=size * 0.03, fill=(10, 14, 20))
    d.rounded_rectangle([size * 0.525, eye_y, size * 0.645, eye_y + eye_h], radius=size * 0.012, fill=(10, 14, 20))
    # 인간 쪽 눈동자(둥근) / 기계 쪽 눈(사각 픽셀)
    d.ellipse([size * 0.392, eye_y + size * 0.012, size * 0.392 + size * 0.056, eye_y + size * 0.012 + size * 0.056], fill=(240, 248, 255))
    d.rectangle([size * 0.556, eye_y + size * 0.017, size * 0.614, eye_y + size * 0.017 + size * 0.042], fill=(245, 240, 255))

    # 기계 쪽 회로 점 3개
    for i, (cx, cy, r) in enumerate([(0.565, 0.30, 0.014), (0.615, 0.345, 0.010), (0.590, 0.255, 0.008)]):
        d.ellipse([size * (cx - r), size * (cy - r), size * (cx + r), size * (cy + r)], fill=(230, 210, 255))
    d.line([(size * 0.565, size * 0.30), (size * 0.625, size * 0.30)], fill=(230, 210, 255), width=max(1, int(size * 0.008)))
    d.line([(size * 0.625, size * 0.30), (size * 0.640, size * 0.345)], fill=(230, 210, 255), width=max(1, int(size * 0.008)))

    # 스캔 라인 (눈을 가로지르는 청록 선)
    scan_y = size * 0.385
    line = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ld = ImageDraw.Draw(line)
    ld.rectangle([0, scan_y - size * 0.006, size, scan_y + size * 0.006], fill=LINE + (170,))
    line = line.filter(ImageFilter.GaussianBlur(size * 0.004))
    img.paste(Image.new("RGB", (size, size), LINE), (0, 0), line.split()[3].point(lambda v: int(v * 0.85)))

    # 세로 분할선
    d = ImageDraw.Draw(img)
    d.line([(size * 0.5, size * 0.16), (size * 0.5, size * 0.86)], fill=(255, 255, 255, 90), width=max(1, int(size * 0.006)))
    return img


def square(img, size, scale=1.0):
    canvas = img.resize((size, size), Image.LANCZOS)
    if scale >= 0.999:
        return canvas
    bg = canvas.getpixel((1, 1))
    out = Image.new("RGB", (size, size), bg)
    inner = int(round(size * scale))
    off = (size - inner) // 2
    out.paste(canvas.resize((inner, inner), Image.LANCZOS), (off, off))
    return out


def main():
    base = art(S)
    OUT.mkdir(parents=True, exist_ok=True)
    LISTING.mkdir(parents=True, exist_ok=True)
    ONESTORE.mkdir(parents=True, exist_ok=True)

    base.save(HERE / "ms-store" / "icon-1024.png", optimize=True)
    for size in (192, 512, 1024):
        square(base, size).save(OUT / f"icon-{size}.png", optimize=True)
    for size in (192, 512):
        square(base, size, 0.78).save(OUT / f"icon-maskable-{size}.png", optimize=True)
    square(base, 180).save(OUT / "apple-touch-icon-180.png", optimize=True)
    for size in (16, 32, 48):
        square(base, size).save(OUT / f"favicon-{size}.png", optimize=True)

    square(base, 300).save(LISTING / "app-icon-300x300.png", optimize=True)
    square(base, 1024).save(LISTING / "package-logo-1024.png", optimize=True)
    square(base, 512).save(ONESTORE / "icon-512x512.png", optimize=True)

    for p in sorted(OUT.iterdir()):
        print(p.name, Image.open(p).size, p.stat().st_size)


if __name__ == "__main__":
    main()
