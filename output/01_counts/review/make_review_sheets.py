"""Draws 4 contact sheets (25 cameras each): one weekday-evening frame per camera
with its counted YOLO boxes. Green=car, blue=bus/truck, red=two-wheeler/person."""
import csv, sys
from pathlib import Path
from PIL import Image, ImageDraw
base = Path(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
rows = list(csv.DictReader(open(base / "output/01_counts/review/review_boxes.csv", encoding="utf-8")))
frames = {}
for r in rows:
    f = frames.setdefault(r["camera_id"], {"file": r["file_name"], "n": r["total_vehicles"], "boxes": []})
    if r["cls_name"]:
        f["boxes"].append((r["cls_name"], *[float(r[k]) for k in ("x1", "y1", "x2", "y2")]))
cams = sorted(frames, key=int)
COL = {"car": (0, 220, 0), "bus": (40, 120, 255), "truck": (40, 120, 255)}
W, H, S = 352, 288, 2
for p in range(0, len(cams), 25):
    sheet = Image.new("RGB", (5 * W * S // 2, 5 * (H * S // 2 + 22)), "white")
    for i, c in enumerate(cams[p:p + 25]):
        f = frames[c]
        img = Image.open(base / "cctv_images" / c / f["file"]).convert("RGB")
        d = ImageDraw.Draw(img)
        for name, x1, y1, x2, y2 in f["boxes"]:
            d.rectangle([x1, y1, x2, y2], outline=COL.get(name, (255, 0, 0)), width=1)
        img = img.resize((W * S // 2, H * S // 2))
        x, y = (i % 5) * W * S // 2, (i // 5) * (H * S // 2 + 22)
        sheet.paste(img, (x, y + 22))
        ImageDraw.Draw(sheet).text((x + 4, y + 4), f"cam {c}  |  counted {float(f['n']):.0f}", fill=(0, 0, 0))
    sheet.save(out / f"review_sheet_{p // 25 + 1}.jpg", quality=85)
    print("saved", out / f"review_sheet_{p // 25 + 1}.jpg")
