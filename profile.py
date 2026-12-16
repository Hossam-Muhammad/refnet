import io, random
from PIL import Image, ImageDraw, ImageFont

FIRST = ["Omar", "Youssef", "Karim", "Daniel", "Ethan", "Lucas", "Ayaan", "Mateo",
         "Nathan", "Arjun", "Diego", "Tariq", "Samuel", "Andre", "Hamza", "Ravi",
         "Mariam", "Salma", "Nour", "Hana", "Sofia", "Aisha", "Layla", "Priya"]
LAST = ["Hassan", "Nakamura", "Rivera", "Patel", "Zhang", "Bennett", "Haddad",
        "Silva", "Mensah", "Ivanov", "Rahman", "Torres", "Farouk", "Novak"]
PALETTE = [((32, 74, 135), (86, 148, 214)), ((18, 92, 78), (74, 168, 141)),
           ((96, 44, 108), (176, 106, 190)), ((122, 62, 20), (216, 148, 84)),
           ((26, 34, 60), (92, 108, 158))]


def person():
    f, l = random.choice(FIRST), random.choice(LAST)
    return f, l, f"{f.lower()}{random.randint(1000, 99999)}"


def avatar(seed):
    w = 512
    im = Image.new("RGB", (w, w), (30, 30, 34))
    d = ImageDraw.Draw(im)
    top, bot = random.choice(PALETTE)
    for y in range(w):
        t = y / w
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    try:
        f = ImageFont.truetype("arialbd.ttf", 210)
    except Exception:
        f = ImageFont.load_default()
    d.text((w // 2, w // 2 - 12), seed, font=f, fill=(255, 255, 255), anchor="mm")
    d.ellipse([-w * 0.25, w * 0.72, w * 1.25, w * 1.9], fill=(255, 255, 255, 40))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=92)
    buf.seek(0)
    buf.name = "avatar.jpg"
    return buf