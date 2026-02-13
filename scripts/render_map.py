import os
from pathlib import Path
import pandas as pd
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib.font_manager as fm


def get_ttf_font(size, family="DejaVu Sans"):
    path = fm.findfont(fm.FontProperties(family=family), fallback_to_default=True)
    return ImageFont.truetype(path, size=size)


def _hsv_to_rgb(h, s, v):
    if s == 0.0:
        return v, v, v
    i = int(h * 6.0)
    f = (h * 6.0) - i
    i = i % 6
    p = v * (1.0 - s)
    q = v * (1.0 - s * f)
    t = v * (1.0 - s * (1.0 - f))
    if i == 0: return v, t, p
    if i == 1: return q, v, p
    if i == 2: return p, v, t
    if i == 3: return p, q, v
    if i == 4: return t, p, v
    return v, p, q


def _make_color_map(categories):
    cats = sorted(pd.unique(categories.astype(str)), key=lambda s: s.lower())
    n = max(1, len(cats))
    cmap = {}
    for idx, c in enumerate(cats):
        h = (idx / n) % 1.0
        s = 0.75
        v = 0.95
        r, g, b = _hsv_to_rgb(h, s, v)
        cmap[c] = (int(r * 255), int(g * 255), int(b * 255))
    return cmap


def map_points_on_graph(
    bg_png_path,
    csv_path,
    plot_px,
    data_bounds,
    you_are_here=None,
    here_text_size=None,
    out_path=None,
    resize_to=None,
    point_radius=6,
    point_alpha=220,
    show_labels=True,
    label_size=14,
    categories_keep=None,
    other_points_scale=0.7,
    other_points_alpha=None,
    show_legend=True,
    legend_xy=None,
    legend_anchor="br",
    legend_bg_alpha=160,
    legend_padding=12,
    delimiter=",",
    header=True,
    y_up=True,
    dataScaler=1.0
):
    bg = Image.open(bg_png_path).convert("RGBA")
    if resize_to is not None:
        W, H = int(resize_to[0]), int(resize_to[1])
        bg = bg.resize((W, H), resample=Image.Resampling.LANCZOS)
    w, h = bg.size
    xmin_px, xmax_px, ymin_px, ymax_px = plot_px
    x_min, x_max, y_min, y_max = data_bounds
    if isinstance(dataScaler, (list, tuple, np.ndarray)):
        sx, sy = float(dataScaler[0]), float(dataScaler[1])
    else:
        sx = sy = float(dataScaler)
    def _read_table_auto(path):
        for sep in [delimiter, "\t", ";", ",", "|"]:
            try:
                df0 = pd.read_csv(path, sep=sep, header=0 if header else None)
                if df0.shape[1] >= 4:
                    return df0
            except Exception:
                pass
        raise ValueError("Impossible de lire le CSV.")
    df = _read_table_auto(csv_path)
    if header:
        c0, c1, c2, c3 = df.columns[:4]
        cat = df[c0].astype(str)
        lab = df[c1].astype(str)
        xs = pd.to_numeric(df[c2], errors="coerce")
        ys = pd.to_numeric(df[c3], errors="coerce")
    else:
        cat = df.iloc[:, 0].astype(str)
        lab = df.iloc[:, 1].astype(str)
        xs = pd.to_numeric(df.iloc[:, 2], errors="coerce")
        ys = pd.to_numeric(df.iloc[:, 3], errors="coerce")
    valid = xs.notna() & ys.notna()
    cat = cat[valid].reset_index(drop=True)
    lab = lab[valid].reset_index(drop=True)
    xs = xs[valid].to_numpy(float)
    ys = ys[valid].to_numpy(float)
    if categories_keep is None:
        keep_mask = np.ones(len(xs), dtype=bool)
        keep_set = None
    else:
        keep_set = set([str(c) for c in categories_keep])
        keep_mask = np.array([str(c) in keep_set for c in cat], dtype=bool)
    cmap = _make_color_map(cat)
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font = get_ttf_font(label_size)
    px_w = xmax_px - xmin_px
    px_h = ymax_px - ymin_px
    def data_to_px(x, y):
        x_s = x_min + (x - x_min) * sx
        y_s = y_min + (y - y_min) * sy
        xn = (x_s - x_min) / (x_max - x_min)
        yn = (y_s - y_min) / (y_max - y_min)
        px = xmin_px + xn * px_w
        py = ymax_px - yn * px_h if y_up else ymin_px + yn * px_h
        return px, py
    pr_keep = int(max(1, point_radius))
    pr_other = int(max(1, round(point_radius * other_points_scale)))
    for i in range(len(xs)):
        px, py = data_to_px(xs[i], ys[i])
        rr, gg, bb = cmap.get(str(cat[i]), (255, 255, 255))
        if keep_mask[i]:
            pr = pr_keep
            a = point_alpha
        else:
            pr = pr_other
            a = point_alpha if other_points_alpha is None else other_points_alpha
        draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(rr, gg, bb, a))
        if keep_mask[i] and show_labels:
            t = str(lab[i]).strip()
            if t:
                tx = px + 6
                ty = py - 6
                for ox, oy in [(-1,0),(1,0),(0,-1),(0,1)]:
                    draw.text((tx + ox, ty + oy), t, font=font, fill=(255,255,255,200))
                draw.text((tx, ty), t, font=font, fill=(0,0,0,255))
    # YOU ARE HERE
    if you_are_here is not None:
        px, py = data_to_px(float(you_are_here[0]), float(you_are_here[1]))
        here_r = max(pr_keep + 5, 10)
        draw.ellipse([px - here_r - 3, py - here_r - 3,
                      px + here_r + 3, py + here_r + 3],
                     fill=(255,255,255,255))
        draw.ellipse([px - here_r, py - here_r,
                      px + here_r, py + here_r],
                     fill=(0,0,0,255))
        if here_text_size is None:
            here_text_size = max(int(label_size * 3.0), label_size + 18)
        here_font = get_ttf_font(here_text_size)
        text = "you are here"
        bbox = draw.textbbox((0, 0), text, font=here_font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        mid_px = (xmin_px + xmax_px) * 0.5
        dx = 60
        dy = 55
        gap = 14
        if px < mid_px:
            tx = px + dx
            anchor_x = tx - gap
        else:
            tx = px - dx - text_w
            anchor_x = tx + text_w + gap
        ty = py - dy
        anchor_y = ty + text_h * 0.55
        draw.line([(px, py), (anchor_x, anchor_y)], fill=(0,0,0,255), width=3)
        for ox in range(-4,5):
            for oy in range(-4,5):
                if ox == 0 and oy == 0:
                    continue
                draw.text((tx+ox, ty+oy), text, font=here_font, fill=(255,255,255,240))
        draw.text((tx, ty), text, font=here_font, fill=(0,0,0,255))
    out = Image.alpha_composite(bg, overlay)
    if out_path:
        out.save(out_path, "PNG")
    return out


if __name__ == '__main__':
    cwd = Path().resolve()
    os.chdir(cwd)
    print('Working dir set to:', os.getcwd())
    bg = './pic_custom_bg.jpg'
    csv = './sky_data_mean_meditation.csv'
    plot_px = (50, 1050, 55, 1251)
    data_bounds = (0.45, 0.95, 0.10, 0.50)
    img = map_points_on_graph(
        bg, csv,
        plot_px=plot_px,
        data_bounds=data_bounds,
        resize_to=(1094, 1271),
        delimiter=',',
        you_are_here=(0.78, 0.31),
        here_text_size = 24,
        categories_keep=['WML_Tokyo', 'ALL_HERE', 'ERKIN_1Hz'],
        show_legend=True,
        legend_xy=(1020, 1140),
        legend_anchor='br',
        dataScaler=0.6,
        out_path='out_render.png'
    )
    print('Saved out_render.png')
