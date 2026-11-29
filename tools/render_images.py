"""Render the box images (images/*.png) from images/src/*.scad and turn them black and white.
usage: python tools/render_images.py   (run from the repo root; needs OpenSCAD and Pillow)"""
import os, subprocess, tempfile, time
from PIL import Image, ImageOps

OPENSCAD = r"C:\Program Files\OpenSCAD\openscad.com"
SIZE = "4500,3000"
IMAGES = [  # output, scene, camera (gimbal rx,ry,rz), extra -D defines
    ("images/bedrock_riser_bw.png",      "images/src/riser_in_use.scad", "62,0,-28", []),
    ("images/bedrock_riser_dims_bw.png", "images/src/riser_in_use.scad", "62,0,-28", ["dims=true"]),
    ("images/bedrock_stack_30_bw.png",   "images/src/stack_packed.scad", "55,0,240", ["n=30"]),
    ("images/bedrock_linked_3_bw.png",   "images/src/linked.scad",       "72,0,-55", ["n=3"]),
]

def to_bw(src, dst, margin=120):
    """Background to pure white, part to grayscale with more contrast, cropped with a margin, 300 dpi."""
    im = Image.open(src).convert("RGB"); bg = im.getpixel((5, 5))
    g = im.convert("L"); px, gp = im.load(), g.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            if max(abs(a - b) for a, b in zip(px[x, y], bg)) <= 6: gp[x, y] = 255
            else: gp[x, y] = max(0, min(255, int((gp[x, y] - 60) * 1.25)))
    b = ImageOps.invert(g).getbbox()
    tmp = dst + ".tmp.png"
    g.crop((max(0, b[0] - margin), max(0, b[1] - margin), min(w, b[2] + margin), min(h, b[3] + margin))).save(tmp, dpi=(300, 300))
    for i in range(20):                  # an image viewer holding the old file open can block the swap for a moment
        try:
            os.replace(tmp, dst); return
        except OSError:
            time.sleep(0.5)
    raise SystemExit(f"could not replace {dst} (close it in the image viewer); new image left at {tmp}")

for out, scene, cam, defs in IMAGES:
    raw = os.path.join(tempfile.gettempdir(), "render_" + os.path.basename(out))
    cmd = [OPENSCAD, "-o", raw, f"--imgsize={SIZE}", "--viewall", "--autocenter", "--projection=p",
           "--colorscheme=Tomorrow", f"--camera=0,0,0,{cam},0"] + sum((["-D", d] for d in defs), []) + [scene]
    subprocess.run(cmd, check=True, capture_output=True)
    to_bw(raw, out)
    print(out, Image.open(out).size)
