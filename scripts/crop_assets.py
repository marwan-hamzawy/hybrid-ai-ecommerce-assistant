from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public" / "assets"
OUT.mkdir(parents=True, exist_ok=True)


def crop(src: str, box: tuple[int, int, int, int], name: str, size: tuple[int, int] | None = None) -> None:
    image = Image.open(ROOT / src).convert("RGB")
    region = image.crop(box)
    if size:
        region.thumbnail(size, Image.Resampling.LANCZOS)
    region.save(OUT / name, "WEBP", quality=92)


assets = [
    ("platform_homepage.jpeg", (396, 118, 582, 240), "hero-bag.webp", (430, 290)),
    ("platform_homepage.jpeg", (54, 450, 129, 514), "beetroot.webp", (220, 180)),
    ("platform_homepage.jpeg", (155, 450, 226, 518), "avocado.webp", (220, 180)),
    ("platform_homepage.jpeg", (286, 453, 337, 509), "szam.webp", (180, 180)),
    ("platform_homepage.jpeg", (388, 441, 456, 513), "beef.webp", (220, 180)),
    ("platform_homepage.jpeg", (523, 455, 574, 520), "sprite.webp", (180, 180)),
    ("platform_homepage_second part.jpeg", (52, 252, 106, 327), "plant-hunter.webp", (180, 180)),
    ("platform_homepage_second part.jpeg", (147, 253, 219, 306), "carrot.webp", (220, 180)),
    ("platform_homepage_second part.jpeg", (272, 254, 349, 308), "cucumber.webp", (220, 180)),
    ("platform_homepage_second part.jpeg", (400, 250, 452, 320), "lays.webp", (180, 180)),
    ("platform_homepage_second part.jpeg", (512, 251, 587, 322), "cabbage.webp", (220, 180)),
    ("platform_homepage_rest of the page.jpg", (36, 27, 156, 230), "promo-rice.webp", (260, 380)),
    ("platform_homepage_rest of the page.jpg", (167, 27, 292, 230), "promo-peanut.webp", (260, 380)),
    ("platform_homepage_rest of the page.jpg", (303, 27, 426, 230), "promo-skipppy.webp", (260, 380)),
    ("platform_homepage_rest of the page.jpg", (438, 27, 562, 230), "promo-cereal.webp", (260, 380)),
    ("platform_homepage_rest of the page.jpg", (45, 345, 100, 421), "deer.webp", (180, 180)),
    ("platform_homepage_rest of the page.jpg", (153, 349, 218, 405), "fish.webp", (220, 180)),
    ("platform_homepage_rest of the page.jpg", (267, 342, 329, 421), "royal-mix.webp", (180, 180)),
    ("platform_homepage_rest of the page.jpg", (372, 340, 445, 414), "frozen-meat.webp", (220, 180)),
    ("platform_homepage_rest of the page.jpg", (496, 346, 560, 408), "chicken.webp", (220, 180)),
]


for item in assets:
    crop(*item)

print(f"Created {len(assets)} assets in {OUT}")
