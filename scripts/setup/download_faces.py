import os
import requests
from io import BytesIO
from PIL import Image, ImageDraw, ImageOps

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FACES_DIR = os.path.join(BASE_DIR, 'media', 'faces')
CUTOUTS_DIR = os.path.join(BASE_DIR, 'media', 'face_cutouts')

os.makedirs(FACES_DIR, exist_ok=True)
os.makedirs(CUTOUTS_DIR, exist_ok=True)

PORTRAITS = [
    # Brides
    ('bride_1', 'https://images.unsplash.com/photo-1610030469983-98e550d6193c?w=900&auto=format&fit=crop&q=90'),
    ('bride_2', 'https://images.unsplash.com/photo-1583939003579-730e3918a45a?w=900&auto=format&fit=crop&q=90'),
    ('bride_3', 'https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=900&auto=format&fit=crop&q=90'),
    ('bride_4', 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=900&auto=format&fit=crop&q=90'),
    # Grooms
    ('groom_1', 'https://images.unsplash.com/photo-1617137984095-74e4e5e3613f?w=900&auto=format&fit=crop&q=90'),
    ('groom_2', 'https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=900&auto=format&fit=crop&q=90'),
    ('groom_3', 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=900&auto=format&fit=crop&q=90'),
    ('groom_4', 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=900&auto=format&fit=crop&q=90'),
]

print("Downloading and processing high-quality Bride and Groom face PNGs...")

for name, url in PORTRAITS:
    try:
        r = requests.get(url, timeout=15)
        if r.status_code != 200:
            print(f"Failed to fetch {name}: status {r.status_code}")
            continue

        raw_img = Image.open(BytesIO(r.content)).convert('RGB')

        # 1. Save standard high-resolution square portrait PNG (800x800)
        portrait_800 = ImageOps.fit(raw_img, (800, 800), centering=(0.5, 0.4))
        full_png_path = os.path.join(FACES_DIR, f"{name}.png")
        portrait_800.save(full_png_path, format='PNG', optimize=True)
        print(f"  ✔ Saved Portrait: media/faces/{name}.png ({portrait_800.size[0]}x{portrait_800.size[1]})")

        # 2. Save transparent circular cutout PNG (500x500 RGBA) for caricature body slots
        size = (500, 500)
        cutout = ImageOps.fit(raw_img, size, centering=(0.5, 0.4)).convert('RGBA')

        # Create smooth anti-aliased circle mask
        mask = Image.new('L', (size[0] * 2, size[1] * 2), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((0, 0, size[0] * 2, size[1] * 2), fill=255)
        mask = mask.resize(size, Image.Resampling.LANCZOS)

        cutout.putalpha(mask)
        cutout_png_path = os.path.join(CUTOUTS_DIR, f"{name}_cutout.png")
        cutout.save(cutout_png_path, format='PNG', optimize=True)
        print(f"  ✔ Saved Cutout:   media/face_cutouts/{name}_cutout.png (Transparent Circle RGBA)")

    except Exception as e:
        print(f"Error processing {name}: {e}")

print("\nDone! All high quality Bride and Groom face PNGs stored in media/.")

