from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public" / "assets"
OUT.mkdir(parents=True, exist_ok=True)


def canvas(size=(320, 240)):
    return Image.new("RGBA", size, (255, 255, 255, 0))


def save(image, name):
    image.save(OUT / name, "WEBP", quality=94, method=6)


def text(draw, xy, value, fill="#064945", size=18):
    try:
        font = ImageFont.truetype("arial.ttf", size)
    except OSError:
        font = ImageFont.load_default()
    draw.text(xy, value, fill=fill, font=font)


def product_base(name):
    img = canvas()
    draw = ImageDraw.Draw(img)
    draw.ellipse((34, 38, 286, 210), fill=(233, 247, 238, 170))
    return img, draw


def hero():
    img = canvas((520, 350))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((170, 100, 410, 310), radius=34, fill="#10a66b")
    draw.polygon([(185, 120), (395, 120), (365, 330), (215, 330)], fill="#0ca766")
    draw.arc((225, 42, 350, 170), 200, 340, fill="#d4fff0", width=10)
    draw.rectangle((245, 138, 342, 282), fill="#0c7f61")
    draw.ellipse((260, 245, 296, 281), outline="#eaffd7", width=6)
    draw.line((278, 235, 278, 258), fill="#eaffd7", width=6)
    draw.line((312, 235, 312, 258), fill="#eaffd7", width=6)
    for x, y, c in [(215, 88, "#f37b2e"), (238, 72, "#ff8a37"), (271, 70, "#f15c45")]:
        draw.rounded_rectangle((x, y, x + 34, y + 120), radius=16, fill=c)
        draw.polygon([(x + 12, y), (x + 28, y - 38), (x + 38, y)], fill="#3dbb62")
    for x in [310, 332, 354, 376]:
        draw.line((x, 115, x + 16, 35), fill="#94d05e", width=7)
        draw.line((x + 5, 92, x + 34, 55), fill="#6fb84c", width=5)
    draw.ellipse((292, 96, 356, 156), fill="#82d250")
    draw.ellipse((350, 128, 394, 174), fill="#e73932")
    draw.rectangle((118, 156, 190, 284), fill="#fffdf6")
    draw.rectangle((118, 130, 190, 164), fill="#e9403a")
    return img


def beetroot():
    img, draw = product_base("beetroot")
    draw.ellipse((92, 105, 175, 188), fill="#9e1448")
    draw.ellipse((138, 90, 220, 176), fill="#c51f58")
    draw.ellipse((110, 124, 154, 165), outline="#f07a9f", width=5)
    for x in [122, 145, 168, 190]:
        draw.line((x, 104, x - 30, 52), fill="#9f3158", width=5)
    return img


def avocado():
    img, draw = product_base("avocado")
    draw.ellipse((78, 78, 176, 184), fill="#253b25")
    draw.ellipse((132, 70, 252, 198), fill="#42552c")
    draw.ellipse((150, 89, 233, 178), fill="#cbea80")
    draw.ellipse((175, 114, 211, 151), fill="#9e6230")
    return img


def pack(label, color="#f6f0da"):
    img, draw = product_base("pack")
    draw.rounded_rectangle((108, 52, 212, 198), radius=15, fill=color, outline="#0b5c58", width=4)
    draw.rectangle((108, 52, 212, 88), fill="#e63c36")
    text(draw, (124, 61), label, fill="white", size=17)
    draw.ellipse((132, 113, 188, 170), fill="#fff8dc", outline="#d9bc84", width=4)
    return img


def beef():
    img, draw = product_base("beef")
    draw.polygon([(77, 138), (112, 85), (190, 74), (246, 125), (218, 184), (126, 190)], fill="#c74f52")
    draw.polygon([(110, 125), (145, 95), (207, 123), (181, 166)], fill="#f5b0a8")
    draw.ellipse((182, 52, 238, 98), fill="#8bd15d")
    return img


def can():
    img, draw = product_base("can")
    draw.rounded_rectangle((126, 50, 196, 206), radius=22, fill="#1b8ed8", outline="#0b5c58", width=4)
    draw.rectangle((126, 82, 196, 158), fill="#31bf63")
    text(draw, (142, 102), "Sprite", fill="white", size=19)
    return img


def carrots():
    img, draw = product_base("carrot")
    for offset in [0, 28, 56]:
        draw.polygon([(80 + offset, 94), (198 + offset, 122), (86 + offset, 156)], fill="#f47a25")
        draw.line((91 + offset, 93, 61 + offset, 58), fill="#3a9d43", width=7)
    return img


def cucumber():
    img, draw = product_base("cucumber")
    for y in [88, 118, 148]:
        draw.rounded_rectangle((74, y, 240, y + 34), radius=17, fill="#54b857", outline="#208c45", width=3)
        draw.line((102, y + 7, 212, y + 27), fill="#d6ffd0", width=3)
    return img


def chips():
    img, draw = product_base("chips")
    draw.polygon([(104, 54), (214, 42), (230, 202), (92, 205)], fill="#5a287d")
    draw.polygon([(112, 76), (206, 65), (218, 185), (101, 188)], fill="#6e36a1")
    draw.ellipse((119, 118, 205, 164), fill="#f5d44f")
    text(draw, (132, 74), "Lay's", fill="#ffd947", size=22)
    return img


def cabbage():
    img, draw = product_base("cabbage")
    for box, color in [
        ((78, 70, 240, 200), "#84c95d"),
        ((100, 82, 222, 190), "#a7de74"),
        ((128, 94, 205, 178), "#d4f4a8"),
    ]:
        draw.ellipse(box, fill=color, outline="#4a9f3e", width=3)
    return img


def fish():
    img, draw = product_base("fish")
    draw.ellipse((76, 94, 226, 160), fill="#8fc9d9", outline="#1f6f82", width=4)
    draw.polygon([(220, 126), (270, 88), (268, 166)], fill="#2e7c98")
    draw.ellipse((104, 113, 116, 125), fill="#0b383c")
    return img


def chicken():
    img, draw = product_base("chicken")
    draw.ellipse((92, 104, 220, 185), fill="#efc28b", outline="#c9854f", width=4)
    draw.ellipse((178, 72, 254, 138), fill="#f2cf9e", outline="#c9854f", width=4)
    draw.rectangle((64, 136, 106, 154), fill="#fff0cf")
    return img


def pouch(label, fill="#fff3dc"):
    img, draw = product_base("pouch")
    draw.rounded_rectangle((104, 48, 216, 205), radius=16, fill=fill, outline="#0b5c58", width=4)
    draw.rectangle((104, 48, 216, 88), fill="#0b5c58")
    text(draw, (118, 59), label, fill="white", size=15)
    draw.ellipse((135, 112, 187, 164), fill="#8ddf63")
    return img


save(hero(), "hero-bag.webp")
save(beetroot(), "beetroot.webp")
save(avocado(), "avocado.webp")
save(pack("Snak"), "szam.webp")
save(beef(), "beef.webp")
save(can(), "sprite.webp")
save(pouch("Plant", "#dff4dc"), "plant-hunter.webp")
save(carrots(), "carrot.webp")
save(cucumber(), "cucumber.webp")
save(chips(), "lays.webp")
save(cabbage(), "cabbage.webp")
save(pouch("Deer", "#ffe4dd"), "deer.webp")
save(fish(), "fish.webp")
save(pouch("Royal", "#eff4c8"), "royal-mix.webp")
save(beef(), "frozen-meat.webp")
save(chicken(), "chicken.webp")

print("Generated clean grocery assets")
