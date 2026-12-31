# Tiefenkarten (Depth Anything V2) für die Kamerafahrten
import sys, os, numpy as np, cv2, onnxruntime as ort
M = os.environ.get('MODELS', '/tmp/claude-0/s/264913237526/scratchpad/models'); n = ort.InferenceSession(M + '/depth-anything-v2-base.onnx', providers=['CPUExecutionProvider'])
for f in sys.argv[1:]:
    im = cv2.imread(f'fertig/{f}.jpg'); H, W = im.shape[:2]; s = 700 / max(H, W); h, w = [int(round(q * s / 14)) * 14 for q in (H, W)]
    a = cv2.cvtColor(cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32) / 255; a = (a - [.485, .456, .406]) / [.229, .224, .225]
    d = n.run(None, {n.get_inputs()[0].name: a.transpose(2, 0, 1)[None].astype(np.float32)})[0].squeeze(); lo, hi = np.percentile(d, [1, 99]); d = ((d - lo) / (hi - lo)).clip(0, 1)
    d = cv2.GaussianBlur(cv2.resize(d, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 4); cv2.imwrite(f'fertig/{f}_d.png', cv2.resize((d * 255).clip(0, 255).astype(np.uint8), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)); print(f, h, w)
