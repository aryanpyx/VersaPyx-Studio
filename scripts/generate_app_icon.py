"""Generate crisp multi-resolution desktop application icons for VersaPyx Studio."""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw

ROOT_DIR = Path(__file__).resolve().parent.parent
BRAND_DIR = ROOT_DIR / "assets" / "brand"
PUBLIC_DIR = ROOT_DIR / "public"


def build_icons() -> dict[str, str]:
    BRAND_DIR.mkdir(parents=True, exist_ok=True)
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)

    size = 512
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)

    # Dark graphite rounded squircle frame with subtle hairline border
    dr.rounded_rectangle([24, 24, 488, 488], radius=112, fill=(15, 15, 16, 255), outline=(56, 189, 248, 190), width=12)
    dr.rounded_rectangle([48, 48, 464, 464], radius=92, fill=(22, 24, 30, 255), outline=(237, 237, 237, 36), width=4)

    # Top clapper accent bar
    dr.rounded_rectangle([88, 92, 424, 146], radius=16, fill=(35, 39, 48, 255))
    dr.polygon([(112, 92), (168, 92), (144, 146), (88, 146)], fill=(255, 94, 26, 255))
    dr.polygon([(204, 92), (260, 92), (236, 146), (180, 146)], fill=(56, 189, 248, 255))
    dr.polygon([(296, 92), (352, 92), (328, 146), (272, 146)], fill=(76, 195, 138, 255))

    # Crisp geometric play prism inside frame
    dr.polygon([(176, 194), (374, 300), (176, 406)], fill=(237, 237, 237, 255))
    dr.polygon([(192, 224), (328, 300), (192, 376)], fill=(56, 189, 248, 255))
    dr.polygon([(192, 252), (278, 300), (192, 348)], fill=(255, 94, 26, 255))

    png_256 = BRAND_DIR / "versapyx_256.png"
    ico_path = BRAND_DIR / "versapyx.ico"
    pub_png = PUBLIC_DIR / "versapyx.png"

    resized_256 = im.resize((256, 256), Image.Resampling.LANCZOS)
    resized_256.save(png_256, format="PNG")
    resized_256.save(pub_png, format="PNG")

    im.save(
        ico_path,
        format="ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    return {
        "ico": str(ico_path),
        "png_256": str(png_256),
        "public_png": str(pub_png),
    }


if __name__ == "__main__":
    print(build_icons())
