import numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from matplotlib.path import Path
from PIL import Image, ImageDraw

FONT_PATH = '/mnt/user-data/uploads/NeoFont.ttf'
px_unit = 4

def load_font():
    return TTFont(FONT_PATH)

def get_contours(glyf, glyph_name):
    pen = RecordingPen()
    glyf[glyph_name].draw(pen, glyf)
    contours, cur = [], []
    for op, args in pen.value:
        if op == 'moveTo':
            cur = [args[0]]
        elif op in ('lineTo','qCurveTo'):
            cur.extend(args)
        elif op == 'closePath':
            contours.append(cur); cur = []
    return contours

def glyph_bitmap(font, glyph_name):
    glyf = font['glyf']; hmtx = font['hmtx']
    contours = get_contours(glyf, glyph_name)
    adv = hmtx[glyph_name][0]
    w_px = max(1, round(adv/px_unit)); h_px = 16
    if not contours:
        return np.zeros((h_px,w_px),dtype=bool), w_px, h_px
    verts, codes = [], []
    for c in contours:
        for i,pt in enumerate(c):
            verts.append(pt); codes.append(Path.MOVETO if i==0 else Path.LINETO)
        verts.append(c[0]); codes.append(Path.CLOSEPOLY)
    path = Path(verts, codes)
    xs = (np.arange(w_px)+0.5)*px_unit; ys = (np.arange(h_px)+0.5)*px_unit
    xx,yy = np.meshgrid(xs,ys)
    pts = np.column_stack([xx.ravel(), yy.ravel()])
    mask = path.contains_points(pts, radius=1e-6).reshape(h_px,w_px)
    return np.flipud(mask), w_px, h_px

def render_pixelgrid(grid, w_px, h_px, scale=20, dot_r=0.28, line_w=0.09):
    h,w = grid.shape
    img = Image.new('L',(w_px*scale,h_px*scale),255); d=ImageDraw.Draw(img)
    to_xy = lambda y,x:((x+0.5)*scale,(y+0.5)*scale)
    for y in range(h):
        for x in range(w):
            if not grid[y,x]: continue
            for dy,dx in [(0,1),(1,0)]:
                ny,nx=y+dy,x+dx
                if 0<=ny<h and 0<=nx<w and grid[ny,nx]:
                    x1,y1=to_xy(y,x); x2,y2=to_xy(ny,nx)
                    d.line([x1,y1,x2,y2],fill=0,width=max(1,int(line_w*scale)))
    for y in range(h):
        for x in range(w):
            if grid[y,x]:
                cx,cy=to_xy(y,x); r=dot_r*scale
                d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=0)
    return img

def preview_pair(font, glyph_name):
    grid,w,h = glyph_bitmap(font, glyph_name)
    orig = Image.fromarray((~grid*255).astype('uint8')).resize((w*20,h*20), Image.NEAREST)
    pg = render_pixelgrid(grid,w,h)
    gap=15
    combo = Image.new('L',(orig.width+pg.width+gap,max(orig.height,pg.height)),255)
    combo.paste(orig,(0,0)); combo.paste(pg,(orig.width+gap,0))
    return combo

def downsample_bitmap(grid, factor=2):
    h, w = grid.shape
    h2, w2 = -(-h//factor), -(-w//factor)
    out = np.zeros((h2, w2), dtype=bool)
    for by in range(h2):
        for bx in range(w2):
            block = grid[by*factor:(by+1)*factor, bx*factor:(bx+1)*factor]
            out[by, bx] = block.any()
    return out

def render_pixelgrid_v2(grid, w_px, h_px, scale=40, dot_r=0.30, line_w=0.10, diagonals=True):
    h, w = grid.shape
    img = Image.new('L', (w_px*scale, h_px*scale), 255)
    d = ImageDraw.Draw(img)
    to_xy = lambda y, x: ((x+0.5)*scale, (y+0.5)*scale)
    dirs = [(0,1),(1,0)] + ([(1,1),(1,-1)] if diagonals else [])
    for y in range(h):
        for x in range(w):
            if not grid[y, x]:
                continue
            for dy, dx in dirs:
                ny, nx = y+dy, x+dx
                if 0 <= ny < h and 0 <= nx < w and grid[ny, nx]:
                    x1, y1 = to_xy(y, x); x2, y2 = to_xy(ny, nx)
                    d.line([x1, y1, x2, y2], fill=0, width=max(1, int(line_w*scale)))
    for y in range(h):
        for x in range(w):
            if grid[y, x]:
                cx, cy = to_xy(y, x); r = dot_r*scale
                d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=0)
    return img

def preview_pair_v2(font, glyph_name, downsample=2):
    grid, w, h = glyph_bitmap(font, glyph_name)
    orig = Image.fromarray((~grid*255).astype('uint8')).resize((w*20, h*20), Image.NEAREST)
    small = downsample_bitmap(grid, downsample)
    sh, sw = small.shape
    pg = render_pixelgrid_v2(small, sw, sh, scale=20*downsample)
    gap = 15
    combo = Image.new('L', (orig.width+pg.width+gap, max(orig.height, pg.height)), 255)
    combo.paste(orig, (0,0)); combo.paste(pg, (orig.width+gap, 0))
    return combo

def render_adaptive(grid, w_px, h_px, scale=40, small_r=0.28, big_r=0.55, line_w=0.10):
    h, w = grid.shape
    used = np.zeros_like(grid, dtype=bool)
    node_of = {}  # (y,x) -> node_id
    node_pos = {}  # node_id -> (cy, cx) in pixel-index coords
    node_size = {}  # node_id -> 'big'/'small'
    nid = 0
    # greedy non-overlapping 2x2 block detection
    for y in range(h-1):
        for x in range(w-1):
            if used[y,x] or used[y,x+1] or used[y+1,x] or used[y+1,x+1]:
                continue
            if grid[y,x] and grid[y,x+1] and grid[y+1,x] and grid[y+1,x+1]:
                for (yy,xx) in [(y,x),(y,x+1),(y+1,x),(y+1,x+1)]:
                    used[yy,xx] = True
                    node_of[(yy,xx)] = nid
                node_pos[nid] = (y+0.5, x+0.5)
                node_size[nid] = 'big'
                nid += 1
    # remaining single pixels
    for y in range(h):
        for x in range(w):
            if grid[y,x] and not used[y,x]:
                node_of[(y,x)] = nid
                node_pos[nid] = (y, x)
                node_size[nid] = 'small'
                nid += 1
    # edges from 8-neighborhood adjacency at pixel level, mapped to node ids
    edges = set()
    dirs = [(0,1),(1,0),(1,1),(1,-1)]
    for y in range(h):
        for x in range(w):
            if not grid[y,x]:
                continue
            n1 = node_of[(y,x)]
            for dy,dx in dirs:
                ny,nx = y+dy, x+dx
                if 0<=ny<h and 0<=nx<w and grid[ny,nx]:
                    n2 = node_of[(ny,nx)]
                    if n1 != n2:
                        edges.add(tuple(sorted((n1,n2))))
    img = Image.new('L', (w_px*scale, h_px*scale), 255)
    d = ImageDraw.Draw(img)
    to_xy = lambda cy,cx: ((cx+0.5)*scale, (cy+0.5)*scale)
    for a,b in edges:
        x1,y1 = to_xy(*node_pos[a]); x2,y2 = to_xy(*node_pos[b])
        d.line([x1,y1,x2,y2], fill=0, width=max(1,int(line_w*scale)))
    for n,(cy,cx) in node_pos.items():
        x,y = to_xy(cy,cx)
        r = (big_r if node_size[n]=='big' else small_r) * scale
        d.ellipse([x-r,y-r,x+r,y+r], fill=0)
    return img

def preview_pair_adaptive(font, glyph_name, scale=40):
    grid, w, h = glyph_bitmap(font, glyph_name)
    orig = Image.fromarray((~grid*255).astype('uint8')).resize((w*20, h*20), Image.NEAREST)
    pg = render_adaptive(grid, w, h, scale=scale)
    gap = 15
    combo = Image.new('L', (orig.width+pg.width+gap, max(orig.height, pg.height)), 255)
    combo.paste(orig, (0,0)); combo.paste(pg, (orig.width+gap, 0))
    return combo

def render_adaptive_v2(grid, w_px, h_px, scale=40, r_per_size=0.24, r_base=0.10, line_w=0.10, max_block=6):
    h, w = grid.shape
    used = np.zeros_like(grid, dtype=bool)
    node_of = {}
    node_pos = {}
    node_size = {}
    nid = 0
    for s in range(max_block, 1, -1):
        for y in range(h - s + 1):
            for x in range(w - s + 1):
                block_used = used[y:y+s, x:x+s]
                if block_used.any():
                    continue
                block_grid = grid[y:y+s, x:x+s]
                if block_grid.all():
                    used[y:y+s, x:x+s] = True
                    for yy in range(y, y+s):
                        for xx in range(x, x+s):
                            node_of[(yy,xx)] = nid
                    node_pos[nid] = (y + (s-1)/2, x + (s-1)/2)
                    node_size[nid] = s
                    nid += 1
    for y in range(h):
        for x in range(w):
            if grid[y,x] and not used[y,x]:
                node_of[(y,x)] = nid
                node_pos[nid] = (y, x)
                node_size[nid] = 1
                nid += 1
    edges = set()
    dirs = [(0,1),(1,0),(1,1),(1,-1)]
    for y in range(h):
        for x in range(w):
            if not grid[y,x]:
                continue
            n1 = node_of[(y,x)]
            for dy,dx in dirs:
                ny,nx = y+dy, x+dx
                if 0<=ny<h and 0<=nx<w and grid[ny,nx]:
                    n2 = node_of[(ny,nx)]
                    if n1 != n2:
                        edges.add(tuple(sorted((n1,n2))))
    img = Image.new('L', (w_px*scale, h_px*scale), 255)
    d = ImageDraw.Draw(img)
    to_xy = lambda cy,cx: ((cx+0.5)*scale, (cy+0.5)*scale)
    for a,b in edges:
        x1,y1 = to_xy(*node_pos[a]); x2,y2 = to_xy(*node_pos[b])
        d.line([x1,y1,x2,y2], fill=0, width=max(1,int(line_w*scale)))
    for n,(cy,cx) in node_pos.items():
        x,y = to_xy(cy,cx)
        r = (r_base + r_per_size*node_size[n]) * scale
        d.ellipse([x-r,y-r,x+r,y+r], fill=0)
    return img

def preview_pair_adaptive_v2(font, glyph_name, scale=40, max_block=6):
    grid, w, h = glyph_bitmap(font, glyph_name)
    orig = Image.fromarray((~grid*255).astype('uint8')).resize((w*20, h*20), Image.NEAREST)
    pg = render_adaptive_v2(grid, w, h, scale=scale, max_block=max_block)
    gap = 15
    combo = Image.new('L', (orig.width+pg.width+gap, max(orig.height, pg.height)), 255)
    combo.paste(orig, (0,0)); combo.paste(pg, (orig.width+gap, 0))
    return combo

def render_adaptive_v3(grid, w_px, h_px, scale=40, line_w=0.10, max_block=6, pad_ratio=0.12, corner_ratio=0.35, small_r=0.28):
    h, w = grid.shape
    used = np.zeros_like(grid, dtype=bool)
    node_of = {}
    node_bbox = {}   # nid -> (y0,x0,s)  in cell-index units
    node_pos = {}    # nid -> center (cy,cx) for edge drawing
    nid = 0
    for s in range(max_block, 1, -1):
        for y in range(h - s + 1):
            for x in range(w - s + 1):
                if used[y:y+s, x:x+s].any():
                    continue
                if grid[y:y+s, x:x+s].all():
                    used[y:y+s, x:x+s] = True
                    for yy in range(y, y+s):
                        for xx in range(x, x+s):
                            node_of[(yy,xx)] = nid
                    node_bbox[nid] = (y, x, s)
                    node_pos[nid] = (y + (s-1)/2, x + (s-1)/2)
                    nid += 1
    for y in range(h):
        for x in range(w):
            if grid[y,x] and not used[y,x]:
                node_of[(y,x)] = nid
                node_bbox[nid] = (y, x, 1)
                node_pos[nid] = (y, x)
                nid += 1
    edges = set()
    dirs = [(0,1),(1,0),(1,1),(1,-1)]
    for y in range(h):
        for x in range(w):
            if not grid[y,x]:
                continue
            n1 = node_of[(y,x)]
            for dy,dx in dirs:
                ny,nx = y+dy, x+dx
                if 0<=ny<h and 0<=nx<w and grid[ny,nx]:
                    n2 = node_of[(ny,nx)]
                    if n1 != n2:
                        edges.add(tuple(sorted((n1,n2))))
    img = Image.new('L', (w_px*scale, h_px*scale), 255)
    d = ImageDraw.Draw(img)
    to_xy = lambda cy,cx: ((cx+0.5)*scale, (cy+0.5)*scale)
    for a,b in edges:
        x1,y1 = to_xy(*node_pos[a]); x2,y2 = to_xy(*node_pos[b])
        d.line([x1,y1,x2,y2], fill=0, width=max(1,int(line_w*scale)))
    for n,(y0,x0,s) in node_bbox.items():
        if s == 1:
            cx,cy = to_xy(y0,x0)
            r = small_r*scale
            d.ellipse([cx-r,cy-r,cx+r,cy+r], fill=0)
        else:
            pad = pad_ratio*scale
            rx0, ry0 = x0*scale+pad, y0*scale+pad
            rx1, ry1 = (x0+s)*scale-pad, (y0+s)*scale-pad
            radius = corner_ratio*scale
            d.rounded_rectangle([rx0,ry0,rx1,ry1], radius=radius, fill=0)
    return img

def preview_pair_adaptive_v3(font, glyph_name, scale=40, max_block=6):
    grid, w, h = glyph_bitmap(font, glyph_name)
    orig = Image.fromarray((~grid*255).astype('uint8')).resize((w*20, h*20), Image.NEAREST)
    pg = render_adaptive_v3(grid, w, h, scale=scale, max_block=max_block)
    gap = 15
    combo = Image.new('L', (orig.width+pg.width+gap, max(orig.height, pg.height)), 255)
    combo.paste(orig, (0,0)); combo.paste(pg, (orig.width+gap, 0))
    return combo

def render_adaptive_v4(grid, w_px, h_px, scale=40, line_w=0.10, max_block=6, small_r=0.28):
    import math
    h, w = grid.shape
    used = np.zeros_like(grid, dtype=bool)
    node_of = {}
    node_pos = {}
    node_r = {}
    nid = 0
    for s in range(max_block, 1, -1):
        for y in range(h - s + 1):
            for x in range(w - s + 1):
                if used[y:y+s, x:x+s].any():
                    continue
                if grid[y:y+s, x:x+s].all():
                    used[y:y+s, x:x+s] = True
                    for yy in range(y, y+s):
                        for xx in range(x, x+s):
                            node_of[(yy,xx)] = nid
                    node_pos[nid] = (y + (s-1)/2, x + (s-1)/2)
                    # circumscribed circle radius: half-diagonal of the s x s square
                    node_r[nid] = (s * math.sqrt(2) / 2)
                    nid += 1
    for y in range(h):
        for x in range(w):
            if grid[y,x] and not used[y,x]:
                node_of[(y,x)] = nid
                node_pos[nid] = (y, x)
                node_r[nid] = small_r
                nid += 1
    edges = set()
    dirs = [(0,1),(1,0),(1,1),(1,-1)]
    for y in range(h):
        for x in range(w):
            if not grid[y,x]:
                continue
            n1 = node_of[(y,x)]
            for dy,dx in dirs:
                ny,nx = y+dy, x+dx
                if 0<=ny<h and 0<=nx<w and grid[ny,nx]:
                    n2 = node_of[(ny,nx)]
                    if n1 != n2:
                        edges.add(tuple(sorted((n1,n2))))
    img = Image.new('L', (w_px*scale, h_px*scale), 255)
    d = ImageDraw.Draw(img)
    to_xy = lambda cy,cx: ((cx+0.5)*scale, (cy+0.5)*scale)
    for a,b in edges:
        x1,y1 = to_xy(*node_pos[a]); x2,y2 = to_xy(*node_pos[b])
        d.line([x1,y1,x2,y2], fill=0, width=max(1,int(line_w*scale)))
    for n,(cy,cx) in node_pos.items():
        x,y = to_xy(cy,cx)
        r = node_r[n]*scale
        d.ellipse([x-r,y-r,x+r,y+r], fill=0)
    return img

def preview_pair_adaptive_v4(font, glyph_name, scale=40, max_block=6):
    grid, w, h = glyph_bitmap(font, glyph_name)
    orig = Image.fromarray((~grid*255).astype('uint8')).resize((w*20, h*20), Image.NEAREST)
    pg = render_adaptive_v4(grid, w, h, scale=scale, max_block=max_block)
    gap = 15
    combo = Image.new('L', (orig.width+pg.width+gap, max(orig.height, pg.height)), 255)
    combo.paste(orig, (0,0)); combo.paste(pg, (orig.width+gap, 0))
    return combo

def render_diamond(grid, w_px, h_px, scale=40, line_w=0.10, max_r=3, base_r=0.30, step_r=0.30):
    h, w = grid.shape
    used = np.zeros_like(grid, dtype=bool)
    node_of = {}
    node_pos = {}
    node_level = {}  # diamond radius (0 = single pixel)
    nid = 0

    # precompute diamond offset sets per radius
    diamond_offsets = {}
    for r in range(1, max_r+1):
        offs = [(dy,dx) for dy in range(-r,r+1) for dx in range(-r,r+1) if abs(dy)+abs(dx) <= r]
        diamond_offsets[r] = offs

    for r in range(max_r, 0, -1):
        offs = diamond_offsets[r]
        for y in range(h):
            for x in range(w):
                cells = [(y+dy, x+dx) for dy,dx in offs]
                if any(cy<0 or cy>=h or cx<0 or cx>=w for cy,cx in cells):
                    continue
                if any(used[cy,cx] for cy,cx in cells):
                    continue
                if all(grid[cy,cx] for cy,cx in cells):
                    for cy,cx in cells:
                        used[cy,cx] = True
                        node_of[(cy,cx)] = nid
                    node_pos[nid] = (y, x)
                    node_level[nid] = r
                    nid += 1
    for y in range(h):
        for x in range(w):
            if grid[y,x] and not used[y,x]:
                node_of[(y,x)] = nid
                node_pos[nid] = (y, x)
                node_level[nid] = 0
                nid += 1

    edges = set()
    dirs = [(0,1),(1,0),(1,1),(1,-1)]
    for y in range(h):
        for x in range(w):
            if not grid[y,x]:
                continue
            n1 = node_of[(y,x)]
            for dy,dx in dirs:
                ny,nx = y+dy, x+dx
                if 0<=ny<h and 0<=nx<w and grid[ny,nx]:
                    n2 = node_of[(ny,nx)]
                    if n1 != n2:
                        edges.add(tuple(sorted((n1,n2))))

    img = Image.new('L', (w_px*scale, h_px*scale), 255)
    d = ImageDraw.Draw(img)
    to_xy = lambda cy,cx: ((cx+0.5)*scale, (cy+0.5)*scale)
    for a,b in edges:
        x1,y1 = to_xy(*node_pos[a]); x2,y2 = to_xy(*node_pos[b])
        d.line([x1,y1,x2,y2], fill=0, width=max(1,int(line_w*scale)))
    for n,(cy,cx) in node_pos.items():
        x,y = to_xy(cy,cx)
        r = (base_r + step_r*node_level[n]) * scale
        d.ellipse([x-r,y-r,x+r,y+r], fill=0)
    return img

def preview_pair_diamond(font, glyph_name, scale=40, max_r=3):
    grid, w, h = glyph_bitmap(font, glyph_name)
    orig = Image.fromarray((~grid*255).astype('uint8')).resize((w*20, h*20), Image.NEAREST)
    pg = render_diamond(grid, w, h, scale=scale, max_r=max_r)
    gap = 15
    combo = Image.new('L', (orig.width+pg.width+gap, max(orig.height, pg.height)), 255)
    combo.paste(orig, (0,0)); combo.paste(pg, (orig.width+gap, 0))
    return combo

def render_diamond_v2(grid, w_px, h_px, scale=40, line_w=0.10, base_r=0.30, step_r=0.30):
    from scipy.ndimage import distance_transform_cdt
    h, w = grid.shape
    dist = distance_transform_cdt(grid, metric='taxicab')  # on-pixel -> manhattan dist to nearest off-pixel
    used = np.zeros_like(grid, dtype=bool)
    node_of = {}
    node_pos = {}
    node_level = {}
    nid = 0

    max_d = int(dist.max())
    # order all on-pixels by descending distance value (radius = d-1)
    coords = [(int(dist[y,x]), y, x) for y in range(h) for x in range(w) if grid[y,x]]
    coords.sort(key=lambda t: -t[0])

    for d, y, x in coords:
        if used[y,x]:
            continue
        r = d - 1
        if r < 0:
            r = 0
        # try shrinking r until the diamond fits fully unused (handles overlap conflicts)
        while r > 0:
            offs = [(dy,dx) for dy in range(-r,r+1) for dx in range(-r,r+1) if abs(dy)+abs(dx) <= r]
            cells = [(y+dy, x+dx) for dy,dx in offs]
            if all(0<=cy<h and 0<=cx<w and grid[cy,cx] and not used[cy,cx] for cy,cx in cells):
                break
            r -= 1
        if r == 0:
            cells = [(y,x)]
        for cy,cx in cells:
            used[cy,cx] = True
            node_of[(cy,cx)] = nid
        node_pos[nid] = (y, x)
        node_level[nid] = r
        nid += 1

    edges = set()
    dirs = [(0,1),(1,0),(1,1),(1,-1)]
    for y in range(h):
        for x in range(w):
            if not grid[y,x]:
                continue
            n1 = node_of[(y,x)]
            for dy,dx in dirs:
                ny,nx = y+dy, x+dx
                if 0<=ny<h and 0<=nx<w and grid[ny,nx]:
                    n2 = node_of[(ny,nx)]
                    if n1 != n2:
                        edges.add(tuple(sorted((n1,n2))))

    img = Image.new('L', (w_px*scale, h_px*scale), 255)
    d_ = ImageDraw.Draw(img)
    to_xy = lambda cy,cx: ((cx+0.5)*scale, (cy+0.5)*scale)
    for a,b in edges:
        x1,y1 = to_xy(*node_pos[a]); x2,y2 = to_xy(*node_pos[b])
        d_.line([x1,y1,x2,y2], fill=0, width=max(1,int(line_w*scale)))
    for n,(cy,cx) in node_pos.items():
        x,y = to_xy(cy,cx)
        r = (base_r + step_r*node_level[n]) * scale
        d_.ellipse([x-r,y-r,x+r,y+r], fill=0)
    return img

def preview_pair_diamond_v2(font, glyph_name, scale=40):
    grid, w, h = glyph_bitmap(font, glyph_name)
    orig = Image.fromarray((~grid*255).astype('uint8')).resize((w*20, h*20), Image.NEAREST)
    pg = render_diamond_v2(grid, w, h, scale=scale)
    gap = 15
    combo = Image.new('L', (orig.width+pg.width+gap, max(orig.height, pg.height)), 255)
    combo.paste(orig, (0,0)); combo.paste(pg, (orig.width+gap, 0))
    return combo

def render_diamond_v3(grid, w_px, h_px, scale=40, line_w=0.10, base_r=0.30, step_r=0.30, max_r=2):
    from scipy.ndimage import distance_transform_cdt
    h, w = grid.shape
    dist = distance_transform_cdt(grid, metric='taxicab')
    used = np.zeros_like(grid, dtype=bool)
    node_of = {}
    node_pos = {}
    node_level = {}
    nid = 0

    coords = [(int(dist[y,x]), y, x) for y in range(h) for x in range(w) if grid[y,x]]
    coords.sort(key=lambda t: -t[0])

    for d, y, x in coords:
        if used[y,x]:
            continue
        r = min(d - 1, max_r)
        if r < 0:
            r = 0
        while r > 0:
            offs = [(dy,dx) for dy in range(-r,r+1) for dx in range(-r,r+1) if abs(dy)+abs(dx) <= r]
            cells = [(y+dy, x+dx) for dy,dx in offs]
            if all(0<=cy<h and 0<=cx<w and grid[cy,cx] and not used[cy,cx] for cy,cx in cells):
                break
            r -= 1
        if r == 0:
            cells = [(y,x)]
        for cy,cx in cells:
            used[cy,cx] = True
            node_of[(cy,cx)] = nid
        node_pos[nid] = (y, x)
        node_level[nid] = r
        nid += 1

    edges = set()
    dirs = [(0,1),(1,0),(1,1),(1,-1)]
    for y in range(h):
        for x in range(w):
            if not grid[y,x]:
                continue
            n1 = node_of[(y,x)]
            for dy,dx in dirs:
                ny,nx = y+dy, x+dx
                if 0<=ny<h and 0<=nx<w and grid[ny,nx]:
                    n2 = node_of[(ny,nx)]
                    if n1 != n2:
                        edges.add(tuple(sorted((n1,n2))))

    img = Image.new('L', (w_px*scale, h_px*scale), 255)
    d_ = ImageDraw.Draw(img)
    to_xy = lambda cy,cx: ((cx+0.5)*scale, (cy+0.5)*scale)
    for a,b in edges:
        x1,y1 = to_xy(*node_pos[a]); x2,y2 = to_xy(*node_pos[b])
        d_.line([x1,y1,x2,y2], fill=0, width=max(1,int(line_w*scale)))
    for n,(cy,cx) in node_pos.items():
        x,y = to_xy(cy,cx)
        r = (base_r + step_r*node_level[n]) * scale
        d_.ellipse([x-r,y-r,x+r,y+r], fill=0)
    return img

def preview_pair_diamond_v3(font, glyph_name, scale=40, max_r=2):
    grid, w, h = glyph_bitmap(font, glyph_name)
    orig = Image.fromarray((~grid*255).astype('uint8')).resize((w*20, h*20), Image.NEAREST)
    pg = render_diamond_v3(grid, w, h, scale=scale, max_r=max_r)
    gap = 15
    combo = Image.new('L', (orig.width+pg.width+gap, max(orig.height, pg.height)), 255)
    combo.paste(orig, (0,0)); combo.paste(pg, (orig.width+gap, 0))
    return combo

def render_diamond_v4(grid, w_px, h_px, scale=40, line_w=0.10, max_r=2):
    from scipy.ndimage import distance_transform_cdt
    h, w = grid.shape
    dist = distance_transform_cdt(grid, metric='taxicab')
    used = np.zeros_like(grid, dtype=bool)
    node_of = {}
    node_pos = {}
    node_level = {}
    nid = 0

    coords = [(int(dist[y,x]), y, x) for y in range(h) for x in range(w) if grid[y,x]]
    coords.sort(key=lambda t: -t[0])

    for d, y, x in coords:
        if used[y,x]:
            continue
        r = min(d - 1, max_r)
        if r < 0:
            r = 0
        while r > 0:
            offs = [(dy,dx) for dy in range(-r,r+1) for dx in range(-r,r+1) if abs(dy)+abs(dx) <= r]
            cells = [(y+dy, x+dx) for dy,dx in offs]
            if all(0<=cy<h and 0<=cx<w and grid[cy,cx] and not used[cy,cx] for cy,cx in cells):
                break
            r -= 1
        if r == 0:
            cells = [(y,x)]
        for cy,cx in cells:
            used[cy,cx] = True
            node_of[(cy,cx)] = nid
        node_pos[nid] = (y, x)
        node_level[nid] = r
        nid += 1

    edges = set()
    dirs = [(0,1),(1,0),(1,1),(1,-1)]
    for y in range(h):
        for x in range(w):
            if not grid[y,x]:
                continue
            n1 = node_of[(y,x)]
            for dy,dx in dirs:
                ny,nx = y+dy, x+dx
                if 0<=ny<h and 0<=nx<w and grid[ny,nx]:
                    n2 = node_of[(ny,nx)]
                    if n1 != n2:
                        edges.add(tuple(sorted((n1,n2))))

    img = Image.new('L', (w_px*scale, h_px*scale), 255)
    d_ = ImageDraw.Draw(img)
    to_xy = lambda cy,cx: ((cx+0.5)*scale, (cy+0.5)*scale)
    for a,b in edges:
        x1,y1 = to_xy(*node_pos[a]); x2,y2 = to_xy(*node_pos[b])
        d_.line([x1,y1,x2,y2], fill=0, width=max(1,int(line_w*scale)))
    for n,(cy,cx) in node_pos.items():
        x,y = to_xy(cy,cx)
        lvl = node_level[n]
        r_cells = lvl if lvl >= 1 else 0.5
        r = r_cells * scale
        d_.ellipse([x-r,y-r,x+r,y+r], fill=0)
    return img

def preview_pair_diamond_v4(font, glyph_name, scale=40, max_r=2):
    grid, w, h = glyph_bitmap(font, glyph_name)
    orig = Image.fromarray((~grid*255).astype('uint8')).resize((w*20, h*20), Image.NEAREST)
    pg = render_diamond_v4(grid, w, h, scale=scale, max_r=max_r)
    gap = 15
    combo = Image.new('L', (orig.width+pg.width+gap, max(orig.height, pg.height)), 255)
    combo.paste(orig, (0,0)); combo.paste(pg, (orig.width+gap, 0))
    return combo

def render_diamond_v5(grid, w_px, h_px, scale=40, line_w=0.10, base_r=0.30, step_r=0.30, max_r=3):
    from scipy.ndimage import distance_transform_cdt
    h, w = grid.shape
    dist = distance_transform_cdt(grid, metric='taxicab')
    used = np.zeros_like(grid, dtype=bool)
    node_of = {}
    node_pos = {}
    node_level = {}  # int radius level, or the string '2x2' for the small-square bump
    nid = 0

    coords = [(int(dist[y,x]), y, x) for y in range(h) for x in range(w) if grid[y,x]]
    coords.sort(key=lambda t: -t[0])

    for d, y, x in coords:
        if used[y,x]:
            continue
        r = min(d - 1, max_r)
        if r < 0:
            r = 0
        while r > 0:
            offs = [(dy,dx) for dy in range(-r,r+1) for dx in range(-r,r+1) if abs(dy)+abs(dx) <= r]
            cells = [(y+dy, x+dx) for dy,dx in offs]
            if all(0<=cy<h and 0<=cx<w and grid[cy,cx] and not used[cy,cx] for cy,cx in cells):
                break
            r -= 1
        if r == 0:
            cells = [(y,x)]
        for cy,cx in cells:
            used[cy,cx] = True
            node_of[(cy,cx)] = nid
        node_pos[nid] = (y, x)
        node_level[nid] = r
        nid += 1

    # Post-pass: merge any untouched 2x2 all-level-0 cluster into one slightly-bigger dot
    merged = np.zeros_like(grid, dtype=bool)
    for y in range(h-1):
        for x in range(w-1):
            quad = [(y,x),(y,x+1),(y+1,x),(y+1,x+1)]
            if any(merged[cy,cx] for cy,cx in quad):
                continue
            ids = [node_of.get(c) for c in quad]
            if any(i is None for i in ids):
                continue
            if any(node_level[i] != 0 for i in ids):
                continue
            if len(set(ids)) != 4:
                continue
            for i in set(ids):
                del node_pos[i]
                del node_level[i]
            new_id = nid; nid += 1
            for cy,cx in quad:
                node_of[(cy,cx)] = new_id
                merged[cy,cx] = True
            node_pos[new_id] = (y+0.5, x+0.5)
            node_level[new_id] = '2x2'

    edges = set()
    dirs = [(0,1),(1,0),(1,1),(1,-1)]
    for y in range(h):
        for x in range(w):
            if not grid[y,x]:
                continue
            n1 = node_of[(y,x)]
            for dy,dx in dirs:
                ny,nx = y+dy, x+dx
                if 0<=ny<h and 0<=nx<w and grid[ny,nx]:
                    n2 = node_of[(ny,nx)]
                    if n1 != n2:
                        edges.add(tuple(sorted((n1,n2))))

    img = Image.new('L', (w_px*scale, h_px*scale), 255)
    d_ = ImageDraw.Draw(img)
    to_xy = lambda cy,cx: ((cx+0.5)*scale, (cy+0.5)*scale)
    for a,b in edges:
        x1,y1 = to_xy(*node_pos[a]); x2,y2 = to_xy(*node_pos[b])
        d_.line([x1,y1,x2,y2], fill=0, width=max(1,int(line_w*scale)))
    for n,(cy,cx) in node_pos.items():
        x,y = to_xy(cy,cx)
        lvl = node_level[n]
        lvl_num = 0.5 if lvl == '2x2' else lvl
        r = (base_r + step_r*lvl_num) * scale
        d_.ellipse([x-r,y-r,x+r,y+r], fill=0)
    return img

def preview_pair_diamond_v5(font, glyph_name, scale=40, max_r=3):
    grid, w, h = glyph_bitmap(font, glyph_name)
    orig = Image.fromarray((~grid*255).astype('uint8')).resize((w*20, h*20), Image.NEAREST)
    pg = render_diamond_v5(grid, w, h, scale=scale, max_r=max_r)
    gap = 15
    combo = Image.new('L', (orig.width+pg.width+gap, max(orig.height, pg.height)), 255)
    combo.paste(orig, (0,0)); combo.paste(pg, (orig.width+gap, 0))
    return combo
