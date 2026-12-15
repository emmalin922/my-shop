"""把廠商原圖去背，統一換成小日子乾燥玫瑰風格的商品圖。
用法：python photo.py 輸出資料夾 原圖1 原圖2 ...
每張輸出 1200x1500 WebP：粉色漸層底、拱形背板、柔和陰影，商品置中且大小一致。"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFilter
from rembg import remove, new_session

W, H = 1200, 1500
TOP, BOT = (246, 228, 232), (233, 196, 204)   # 背景漸層
ARCH = (251, 241, 243)                         # 拱形背板
SHADOW = (150, 80, 98)

def backdrop():
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(TOP, BOT)))
    arch = Image.new("L", (W, H), 0)
    ad = ImageDraw.Draw(arch)
    ax0, ax1, atop, abot = 170, W - 170, 150, 1230
    ad.ellipse([ax0, atop, ax1, atop + (ax1 - ax0)], fill=255)
    ad.rectangle([ax0, atop + (ax1 - ax0) // 2, ax1, abot], fill=255)
    bg.paste(Image.new("RGB", (W, H), ARCH), (0, 0), arch.filter(ImageFilter.GaussianBlur(2)))
    floor = Image.new("L", (W, H), 0)
    ImageDraw.Draw(floor).rectangle([0, 1230, W, H], fill=255)
    bg.paste(Image.new("RGB", (W, H), (226, 182, 191)), (0, 0), floor)
    return bg

def style(src, out, session):
    img = Image.open(src).convert("RGBA")
    cut = remove(img, session=session, alpha_matting=True)
    box = cut.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox()
    if not box:
        raise ValueError(f"{src}: 找不到商品")
    cut = cut.crop(box)
    s = min(640 / cut.width, 820 / cut.height)
    cut = cut.resize((max(1, round(cut.width * s)), max(1, round(cut.height * s))), Image.LANCZOS)
    x, y = (W - cut.width) // 2, 1250 - cut.height
    bg = backdrop()
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).ellipse([x + cut.width * .08, 1225, x + cut.width * .92, 1275], fill=110)
    bg.paste(Image.new("RGB", (W, H), SHADOW), (0, 0), sh.filter(ImageFilter.GaussianBlur(22)))
    bg.paste(cut, (x, y), cut)
    bg.save(out, "WEBP", quality=86)

if __name__ == "__main__":
    outdir = pathlib.Path(sys.argv[1]); outdir.mkdir(parents=True, exist_ok=True)
    session = new_session("isnet-general-use")
    for f in sys.argv[2:]:
        o = outdir / (pathlib.Path(f).stem + ".webp")
        style(f, o, session); print("ok", o)
