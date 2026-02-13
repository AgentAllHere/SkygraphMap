from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import matplotlib.font_manager as fm

root = Path('.').resolve()
img_path = root / 'out_render.png'
img = Image.open(img_path).convert('RGBA')
W, H = img.size
overlay = Image.new('RGBA', img.size, (0,0,0,0))
d = ImageDraw.Draw(overlay)

# plot pixel bounds (same as used before)
xmin_px, xmax_px, ymin_px, ymax_px = (50,1050,55,1251)

# move axes slightly up (decrease ymax_px)
shift_up = 40
ymax_px_up = max(ymin_px + 40, ymax_px - shift_up)

# Draw vertical axis line and horizontal axis line
axis_color = (30,30,30,220)
axis_width = 4
arrow_size = 14

d.line([(xmin_px, ymin_px), (xmin_px, ymax_px_up)], fill=axis_color, width=axis_width)
d.line([(xmin_px, ymax_px_up), (xmax_px, ymax_px_up)], fill=axis_color, width=axis_width)

# arrowheads
ax = xmin_px
ay = ymin_px
vx1 = ax - arrow_size/2
vy1 = ay + arrow_size
vx2 = ax + arrow_size/2
vy2 = ay + arrow_size
d.polygon([(ax, ay - 2), (vx1, vy1), (vx2, vy2)], fill=axis_color)

hx = xmax_px
hy = ymax_px_up
hx1 = hx - arrow_size
hy1 = hy - arrow_size/2
hx2 = hx - arrow_size
hy2 = hy + arrow_size/2
d.polygon([(hx + 2, hy), (hx1, hy1), (hx2, hy2)], fill=axis_color)

# labels
try:
    font_path = fm.findfont(fm.FontProperties(family='DejaVu Sans'))
    label_font = ImageFont.truetype(font_path, 20)
    label_font_y = ImageFont.truetype(font_path, 18)
except Exception:
    label_font = None
    label_font_y = None

lab_x = 'Reduction of Mind Wandering'
# center x label
tx = (xmin_px + xmax_px)/2
ty = ymax_px_up + 18
if label_font:
    try:
        wtxt, htxt = label_font.getsize(lab_x)
    except Exception:
        bbox = d.textbbox((0,0), lab_x, font=label_font)
        wtxt = bbox[2]-bbox[0]
    tx = tx - wtxt/2
    d.text((tx, ty), lab_x, fill=axis_color, font=label_font)

lab_y = 'Focal Awareness / Focused Attention'
if label_font_y:
    txt_img = Image.new('RGBA', (300,40),(0,0,0,0))
    td = ImageDraw.Draw(txt_img)
    td.text((0,0), lab_y, font=label_font_y, fill=axis_color)
    rot = txt_img.rotate(90, expand=1)
    rx = xmin_px - 40 - rot.size[0]
    ry = int((ymin_px + ymax_px_up)/2 - rot.size[1]/2)
    overlay.paste(rot, (int(rx), int(ry)), rot)
else:
    d.text((xmin_px - 80, (ymin_px + ymax_px_up)/2), lab_y, fill=axis_color)

out = Image.alpha_composite(img, overlay)
# save previous and new
prev_dir = root / 'previous'
prev_dir.mkdir(exist_ok=True)
# move existing final if exists
final = root / 'out_render_final.png'
if final.exists():
    final.rename(prev_dir / final.name)
out.save(final)
print('saved', final)
