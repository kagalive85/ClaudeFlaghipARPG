"""paintings.py IN_DIR OUT_DIR WEIGHTS [names...]: finish the painted pictures for the game.
Every PNG is enlarged with a small open network (Real-ESRGAN general x4 v3, BSD-3-Clause) so that the brush strokes stay crisp
at 1920x1080, mixed with a plain enlargement to keep the original texture, brought to its final size and saved as JPEG."""
import os, sys, time, numpy as np, torch
from PIL import Image
from safetensors.torch import load_file
class Net(torch.nn.Module):
    def __init__(s, nf=64, nc=32, up=4):
        super().__init__(); n = torch.nn; b = [n.Conv2d(3, nf, 3, 1, 1), n.PReLU(nf)]
        for _ in range(nc): b += [n.Conv2d(nf, nf, 3, 1, 1), n.PReLU(nf)]
        s.body = n.ModuleList(b + [n.Conv2d(nf, 3 * up * up, 3, 1, 1)]); s.up = up
    def forward(s, x):
        y = x
        for l in s.body: y = l(y)
        return torch.nn.functional.pixel_shuffle(y, s.up) + torch.nn.functional.interpolate(x, scale_factor=s.up, mode="nearest")
src, out, weights = sys.argv[1:4]; names = sys.argv[4:] or sorted(f[:-4] for f in os.listdir(src) if f.endswith(".png")); os.makedirs(out, exist_ok=True)
torch.set_num_threads(int(os.environ.get("THREADS", "4"))); net = Net(); net.load_state_dict(load_file(weights)); net.eval()
for n in names:
    t = time.time(); im = Image.open(f"{src}/{n}.png").convert("RGB"); W, H = im.size; size = (1920, 1080) if W > H else (round(W * 1080 / H), 1080)
    x = torch.from_numpy(np.asarray(im).astype("f4") / 255).permute(2, 0, 1)[None]; strips = []; pad = 16; step = 192   # in strips, to spare the memory
    with torch.inference_mode():
        for y0 in range(0, H, step):
            a, b = max(0, y0 - pad), min(H, y0 + step + pad); q = net(x[:, :, a:b]); strips.append(q[:, :, (y0 - a) * 4:(min(H, y0 + step) - a) * 4])
    big = Image.fromarray((torch.cat(strips, 2)[0].permute(1, 2, 0).clamp(0, 1).numpy() * 255 + .5).astype("u1")).resize(size, Image.LANCZOS)
    Image.blend(im.resize(size, Image.LANCZOS), big, 0.72).save(f"{out}/{n}.jpg", quality=91, subsampling=0, optimize=True); print(n, im.size, "->", size, os.path.getsize(f"{out}/{n}.jpg") // 1024, "KB", round(time.time() - t, 1), "s", flush=True)
