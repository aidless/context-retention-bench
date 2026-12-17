#!/usr/bin/env python3
"""生成小红书封面图（1080x1440）：压到 35% 之后，AI 还记得吗？"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

W, H = 1080, 1440
BG = (16, 18, 24)
FG = (240, 240, 235)
DIM = (150, 155, 165)
ACC = (255, 99, 71)
GREEN = (94, 200, 130)

bold = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
reg = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

def f(path, size):
    return ImageFont.truetype(path, size, index=2)  # SC

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

def text(x, y, s, font, fill=FG):
    d.text((x, y), s, font=font, fill=fill)

# 顶部小标
text(70, 80, "CONTEXT RETENTION BENCH · v0.1", f(reg, 30), DIM)

# 标题
text(70, 160, "压到 35% 之后，", f(bold, 92))
text(70, 275, "AI 还记得住吗？", f(bold, 92))

# 副标题
text(70, 420, "同样只留 35% 的材料，5 种压缩方法，5 个案例", f(reg, 40), DIM)

# 条形图
rows = [
    ("不压 full", 0.933, GREEN),
    ("LLM 分块摘要", 0.700, (200, 170, 90)),
    ("关键词筛选", 0.583, (200, 170, 90)),
    ("首尾截断", 0.467, (200, 170, 90)),
    ("DSH 原生压缩", 0.333, ACC),
]
x0, y0 = 70, 540
bar_x, bar_w = 420, 500
for i, (name, val, col) in enumerate(rows):
    y = y0 + i * 130
    text(x0, y + 14, name, f(reg, 40))
    d.rounded_rectangle([bar_x, y + 12, bar_x + bar_w, y + 72], radius=10, fill=(38, 41, 50))
    d.rounded_rectangle([bar_x, y + 12, bar_x + int(bar_w * val / 1.0), y + 72], radius=10, fill=col)
    text(bar_x + bar_w + 24, y + 16, f"{val:.3f}", f(bold, 44), col)

# 结论句
text(70, 1210, "省窗口 ≠ 省对地方。", f(bold, 58), FG)
text(70, 1285, "被压丢的，可能正好是答案要的那句数字。", f(reg, 40), DIM)

# 脚注
text(70, 1360, "5 案例 × 5 臂 = 25 cells · n=5，单次运行 · 代码与用例开源 · 边界见 README", f(reg, 28), DIM)

out = Path(__file__).resolve().parent / "cover-1080x1440.png"
img.save(out)
print(f"wrote {out} ({W}x{H})")
