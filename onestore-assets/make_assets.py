#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""원스토어 판매정보용 이미지 — 아이콘 512×512 · 그래픽 1024×578."""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf"

# 1) 아이콘: 이미 만든 512 아이콘을 그대로 쓴다
icon = Image.open(os.path.join(ROOT, "icons", "icon-512.png")).convert("RGB")
if icon.size != (512, 512):
    icon = icon.resize((512, 512), Image.LANCZOS)
icon.save(os.path.join(HERE, "icon-512x512.png"), optimize=True)

# 2) 그래픽 1024×578: 아이콘 + 제목/부제
W, H = 1024, 578
bg = Image.new("RGB", (W, H), (13, 17, 23))
d = ImageDraw.Draw(bg)
for y in range(H):
    t = y / (H - 1)
    d.line([(0, y), (W, y)], fill=(int(13 + 14 * t), int(17 + 16 * t), int(23 + 22 * t)))

ic = icon.crop((86, 86, 426, 426)).resize((340, 340), Image.LANCZOS).convert("RGBA")
mask = Image.new("L", (340, 340), 0)
md = ImageDraw.Draw(mask)
cx = cy = 169
for r in range(170, 0, -1):
    a = 255 if r <= 102 else int(255 * ((170 - r) / 68.0) ** 1.2)
    md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=max(0, min(255, a)))
ic.putalpha(mask)
bg.paste(ic, (80, 109), ic)

f_big = ImageFont.truetype(FONT, 54)
f_mid = ImageFont.truetype(FONT, 32)
f_small = ImageFont.truetype(FONT, 25)

x = 490
d.text((x, 138), "인간인가 AI인가", font=f_big, fill=(255, 255, 255))
d.text((x, 212), "AI 보안통제국의 심판관", font=f_mid, fill=(88, 166, 255))
d.text((x, 280), "진술·생체 신호·딥 스캔으로 판정", font=f_small, fill=(214, 222, 232))
d.text((x, 322), "181종 사건 · 회차당 60건 심사", font=f_small, fill=(214, 222, 232))
d.text((x, 388), "엔딩 10종 · 도감 180종 · 무료", font=f_small, fill=(139, 148, 158))
d.text((x, 430), "광고 시청은 선택 (멘탈·예산 회복)", font=f_small, fill=(139, 148, 158))

bg.save(os.path.join(HERE, "graphic-1024x578.png"), optimize=True)

for name in ("icon-512x512.png", "graphic-1024x578.png"):
    p = os.path.join(HERE, name)
    im = Image.open(p)
    print(name, im.size, os.path.getsize(p), "bytes")
