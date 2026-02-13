from PIL import Image, ImageDraw
from pathlib import Path
import matplotlib.font_manager as fm
from PIL import ImageFont

def get_ttf_font(size):
    path = fm.findfont(fm.FontProperties(family='DejaVu Sans'), fallback_to_default=True)
    return ImageFont.truetype(path, size=size)

p=Path('SkygraphMap')/'out_render.png'
img=Image.open(p).convert('RGBA')
W,H=img.size
overlay=Image.new('RGBA', img.size, (0,0,0,0))
d=ImageDraw.Draw(overlay)
font=get_ttf_font(14)
# using same plot_px and data_bounds as script
xmin_px, xmax_px, ymin_px, ymax_px = (50,1050,55,1251)
x_min, x_max, y_min, y_max = (0.45,0.95,0.10,0.50)
# draw ticks every 0.1 on x and 0.1 on y
for v in [x_min + i*0.1 for i in range(int((x_max-x_min)/0.1)+1)]:
    xn=(v - x_min)/(x_max - x_min)
    px = xmin_px + xn*(xmax_px - xmin_px)
    d.line([(px, ymax_px),(px, ymax_px+8)], fill=(30,30,30,200), width=2)
    txt = f"{v:.2f}"
    tx = px-10
    ty = ymax_px+10
    # clamp inside image
    tx = max(4, min(W-40, tx))
    d.text((tx, ty), txt, font=font, fill=(30,30,30,220))
for v in [y_min + i*0.1 for i in range(int((y_max-y_min)/0.1)+1)]:
    yn=(v - y_min)/(y_max - y_min)
    py = ymax_px - yn*(ymax_px - ymin_px)
    d.line([(xmin_px-8, py),(xmin_px, py)], fill=(30,30,30,200), width=2)
    txt = f"{v:.2f}"
    tx = xmin_px-45
    ty = py-8
    # clamp inside image
    tx = max(4, min(W-60, tx))
    ty = max(4, min(H-20, ty))
    d.text((tx, ty), txt, font=font, fill=(30,30,30,220))
out=Image.alpha_composite(img, overlay)
out.save(p.parent/'out_render_axis.png')
print('saved')
