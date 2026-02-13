from PIL import Image, ImageDraw
from pathlib import Path

p = Path('SkygraphMap') / 'out_render_axis.png'
img = Image.open(p).convert('RGBA')
W, H = img.size
overlay = Image.new('RGBA', img.size, (0,0,0,0))
d = ImageDraw.Draw(overlay)

# plot pixel bounds (same as used before)
xmin_px, xmax_px, ymin_px, ymax_px = (50,1050,55,1251)

# move axes slightly up (decrease ymax_px)
shift_up = 40
ymax_px_up = max(ymin_px + 40, ymax_px - shift_up)

# Draw vertical axis line (x axis baseline) and horizontal axis line (y axis baseline)
axis_color = (30,30,30,220)
axis_width = 4
arrow_size = 14

# vertical axis at xmin_px from ymin_px to new ymax
d.line([(xmin_px, ymin_px), (xmin_px, ymax_px_up)], fill=axis_color, width=axis_width)
# horizontal axis at new ymax_px_up from xmin_px to xmax_px
d.line([(xmin_px, ymax_px_up), (xmax_px, ymax_px_up)], fill=axis_color, width=axis_width)

# arrowheads: top of vertical axis (pointing up)
ax = xmin_px
ay = ymin_px
vx1 = ax - arrow_size/2
vy1 = ay + arrow_size
vx2 = ax + arrow_size/2
vy2 = ay + arrow_size
d.polygon([(ax, ay - 2), (vx1, vy1), (vx2, vy2)], fill=axis_color)

# arrowhead: right end of horizontal axis (pointing right)
hx = xmax_px
hy = ymax_px_up
hx1 = hx - arrow_size
hy1 = hy - arrow_size/2
hx2 = hx - arrow_size
hy2 = hy + arrow_size/2
d.polygon([(hx + 2, hy), (hx1, hy1), (hx2, hy2)], fill=axis_color)

# axis labels
from PIL import ImageFont
import matplotlib.font_manager as fm
try:
    font_path = fm.findfont(fm.FontProperties(family='DejaVu Sans'))
    label_font = ImageFont.truetype(font_path, 20)
    label_font_y = ImageFont.truetype(font_path, 18)
except Exception:
    label_font = None
    label_font_y = None

# X axis label (right, below)
lab_x = 'Reduction of Mind Wandering'
d.text(( (xmin_px + xmax_px)/2, ymax_px_up + 18), lab_x, fill=axis_color, font=label_font)
# Y axis label (rotated)
lab_y = 'Focal Awareness / Focused Attention'
# draw rotated text by creating a small image
if label_font_y is not None:
    txt_img = Image.new('RGBA', (300,40),(0,0,0,0))
    td = ImageDraw.Draw(txt_img)
    td.text((0,0), lab_y, font=label_font_y, fill=axis_color)
    rot = txt_img.rotate(90, expand=1)
    # place to the left of vertical axis, centered vertically
    rx = xmin_px - 40 - rot.size[0]
    ry = (ymin_px + ymax_px_up)/2 - rot.size[1]/2
    overlay.paste(rot, (int(rx), int(ry)), rot)
else:
    d.text((xmin_px - 80, (ymin_px + ymax_px_up)/2), lab_y, fill=axis_color)

out = Image.alpha_composite(img, overlay)
out_path = p.parent / 'out_render_axis_lines_up_labels.png'
out.save(out_path)
print('saved', out_path)
