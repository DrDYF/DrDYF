"""生成 profile 横幅 .github/profile-banner.png

用法：python tools/make_banner.py
只依赖 Pillow。改下面的参数就行，不用动下面的绘制逻辑。
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

# ---------------- 参数 ----------------
OUT = Path(__file__).resolve().parent.parent / ".github" / "profile-banner.png"

BG_IMAGE = Path(r"C:\Users\Dr_DYF\Desktop\UESTC\DrDYF.github.io\Pictures\background.webp")
PIXEL_FONT = Path(r"C:\Users\Dr_DYF\Desktop\UESTC\DrDYF.github.io\_src\Font.ttf")
CJK_FONT = Path(r"C:\Windows\Fonts\msyhbd.ttc")   # 副标题用的中文粗体

W, H = 1280, 300          # 画布尺寸
CROP_AT = 0.06            # 从背景图的哪个高度开始裁（0=顶部，1=底部）
BLUR = 3                  # 背景模糊半径
BRIGHT = 0.82             # 背景亮度，1.0 是原图
SATURATION = 1.05         # 背景饱和度

NAME = "Dr_DYF"
NAME_SIZE = 116           # 名字字号
NAME_Y = 42               # 名字顶端的位置
UNDERSCORE_GAP = 26       # 下划线占的宽度
NAME_COLOR = (250, 252, 248)

TAGLINE = "Life is short, but art is long."
TAGLINE_SIZE = 24
TAGLINE_Y = 196
TAGLINE_COLOR = (232, 240, 230)

ACCENT = (122, 206, 122)  # 绿色小方块
SCRIM = (6, 10, 8)        # 压暗用的颜色
SCRIM_BASE = 110          # 中间那圈的不透明度
SCRIM_EDGE_ADD = 70       # 往上下边缘再叠多少

# ---------------- 绘制 ----------------
def main() -> None:
    bg = Image.open(BG_IMAGE).convert("RGB")
    bg = bg.resize((W, int(bg.height * W / bg.width)), Image.LANCZOS)
    top = int(bg.height * CROP_AT)
    bg = bg.crop((0, top, W, top + H))
    bg = bg.filter(ImageFilter.GaussianBlur(BLUR))
    bg = ImageEnhance.Brightness(bg).enhance(BRIGHT)
    bg = ImageEnhance.Color(bg).enhance(SATURATION)

    img = bg.convert("RGBA")

    # 中间亮、上下暗的一层罩子，保证字压得住
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for y in range(H):
        edge = abs((y - H / 2) / (H / 2))
        alpha = int(SCRIM_BASE + SCRIM_EDGE_ADD * edge)
        sd.line([(0, y), (W, y)], fill=(*SCRIM, min(alpha, 205)))
    img = Image.alpha_composite(img, scrim)
    d = ImageDraw.Draw(img)

    # 名字拆成 "Dr" + 手画下划线 + "DYF"，字体自带的下划线太宽
    font = ImageFont.truetype(str(PIXEL_FONT), NAME_SIZE)
    a, b = NAME.split("_") if "_" in NAME else (NAME, "")
    ba = d.textbbox((0, 0), a, font=font)
    bb = d.textbbox((0, 0), b, font=font)
    wa, wb = ba[2] - ba[0], bb[2] - bb[0]
    x0 = (W - (wa + UNDERSCORE_GAP + wb)) // 2

    for dx, dy, alpha in ((6, 6, 140), (3, 3, 210)):
        d.text((x0 - ba[0] + dx, NAME_Y - ba[1] + dy), a, font=font, fill=(0, 0, 0, alpha))
        d.text((x0 + wa + UNDERSCORE_GAP - bb[0] + dx, NAME_Y - bb[1] + dy), b, font=font, fill=(0, 0, 0, alpha))
    d.text((x0 - ba[0], NAME_Y - ba[1]), a, font=font, fill=(*NAME_COLOR, 255))
    d.text((x0 + wa + UNDERSCORE_GAP - bb[0], NAME_Y - bb[1]), b, font=font, fill=(*NAME_COLOR, 255))

    if b:
        cap_bottom = NAME_Y + (ba[3] - ba[1]) - 8
        d.rectangle(
            [x0 + wa + 2, cap_bottom, x0 + wa + UNDERSCORE_GAP - 6, cap_bottom + 10],
            fill=(*NAME_COLOR, 255),
        )

    sub_font = ImageFont.truetype(str(CJK_FONT), TAGLINE_SIZE)
    sb = d.textbbox((0, 0), TAGLINE, font=sub_font)
    tx = (W - (sb[2] - sb[0])) // 2
    d.rectangle([tx - 14, TAGLINE_Y + 11, tx - 6, TAGLINE_Y + 19], fill=(*ACCENT, 255))
    d.text((tx, TAGLINE_Y), TAGLINE, font=sub_font, fill=(*TAGLINE_COLOR, 240))

    d.rectangle([0, 0, W - 1, H - 1], outline=(120, 140, 125, 60), width=2)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT, optimize=True)
    print(f"写入 {OUT}  {OUT.stat().st_size:,} 字节")


if __name__ == "__main__":
    main()
