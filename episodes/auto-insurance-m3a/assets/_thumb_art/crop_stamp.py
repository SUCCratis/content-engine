import sys, cv2, numpy as np
src, dst = sys.argv[1], sys.argv[2]
RIGHT = float(sys.argv[3]); X0 = float(sys.argv[4]); Y0 = float(sys.argv[5])
img = cv2.imread(src); h, w = img.shape[:2]
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
# soft paper-coloured patch over the stamp, fading into the sketch like the car's left edge does
d = np.hypot(xx - 1212, yy - 482)
alpha = np.clip((118 - d) / 20.0, 0, 1)
dent = np.hypot(xx - 1096, yy - 406) <= 58           # never touch the dent circle
alpha[dent] = 0
paper_ring = (d > 110) & (d < 150) & (xx > 1215)
paper = np.median(img[paper_ring], axis=0).astype(np.float32)
rng = np.random.default_rng(3)
grain = cv2.GaussianBlur(rng.normal(0, 4, (h, w)).astype(np.float32), (0, 0), 0.9)
patch = paper[None, None, :] + grain[..., None] * 1.6
out = img.astype(np.float32) * (1 - alpha[..., None]) + patch * alpha[..., None]
out = np.clip(out, 0, 255).astype(np.uint8)
W_art = RIGHT - X0; k = w / W_art
M = np.float32([[k, 0, -X0 * k], [0, k, -Y0 * k]])
out = cv2.warpAffine(out, M, (w, h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT_101)
cv2.imwrite(dst, out); print('window', X0, RIGHT, Y0, 'scale', round(k, 3))
