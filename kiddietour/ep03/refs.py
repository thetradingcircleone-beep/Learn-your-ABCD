"""Turn the supplied artwork (A-F worlds) into animatable layers: the animal or
object is cut out with background removal, the hole it leaves in the picture is
inpainted, and a 16:9 background plate is made from the rest."""
import os
import numpy as np
import cv2
from PIL import Image, ImageFilter
from rembg import remove, new_session

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, 'assets', 'refs')
W, H = 1920, 1080

# name: (file, band_y0 for the 16:9 plate, background blur, [cutouts: (key, box)])
PLATES = {
    'apple':  ('apple_tree.jpg', 120, 3.0, [('elephant_old', (200, 220, 830, 1000), False)]),
    'ball':   ('playground.jpg', 330, 3.5, []),
    'cat':    ('kitten.jpg', 250, 4.0, [('kitten', (150, 150, 900, 870), True)]),
    'dog':    ('puppy.jpg', 300, 3.5, [('puppy', (320, 230, 720, 810), True)]),
    'elephant': ('elephants.jpg', 260, 2.0, []),
    'fish':   ('fish.jpg', 200, 3.0, [('fish_blue', (70, 555, 530, 900), True), ('fish_pink', (420, 40, 1015, 680), True)]),
}


def build(out_dir):
    sess = new_session('u2net')
    os.makedirs(out_dir, exist_ok=True)
    info = {}
    for name, (fn, y0, blur, cuts) in PLATES.items():
        src = Image.open(os.path.join(REF, fn)).convert('RGB')
        rgb = np.asarray(src).copy()
        hole = np.zeros(rgb.shape[:2], np.uint8)
        info[name] = {}
        for key, (x0, y0b, x1, y1), keep in cuts:
            crop = src.crop((x0, y0b, x1, y1))
            cut = remove(crop, session=sess, post_process_mask=True)
            a = np.asarray(cut)[..., 3]
            hole[y0b:y1, x0:x1] = np.maximum(hole[y0b:y1, x0:x1], (a > 40).astype(np.uint8) * 255)
            if keep:
                bb = cut.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()
                cut = cut.crop(bb)
                cut.save(os.path.join(out_dir, f'cut_{key}.png'))
                # centre of the cutout in plate pixel coordinates (for a seamless start)
                sx = W / 1024.0
                cx = (x0 + bb[0] + cut.width / 2) * sx
                cy = (y0b + bb[1] + cut.height / 2 - y0) * sx
                info[name][key] = (cx, cy, sx)
        if hole.any():
            hole = cv2.dilate(hole, np.ones((25, 25), np.uint8))
            rgb = cv2.inpaint(rgb, hole, 15, cv2.INPAINT_TELEA)
            # soften the filled region a lot so it reads as out-of-focus scenery
            soft = cv2.GaussianBlur(rgb, (0, 0), 14)
            m = cv2.GaussianBlur(hole.astype(np.float32) / 255, (0, 0), 12)[..., None]
            rgb = (rgb * (1 - m) + soft * m).astype(np.uint8)
        plate = Image.fromarray(rgb).crop((0, y0, 1024, y0 + 576)).resize((W, H), Image.LANCZOS)
        if blur:
            plate = plate.filter(ImageFilter.GaussianBlur(blur))
        plate.save(os.path.join(out_dir, f'plate_{name}.png'))
    return info


if __name__ == '__main__':
    import json, sys
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'build')
    print(json.dumps(build(out), indent=1))
