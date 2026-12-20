"""ONNX CPU detector adapters. All returned boxes are source pixel XYXY."""

from pathlib import Path
import importlib.util

GENERAL = Path("yolox_tiny.onnx")
AERIAL = Path("aerial11.onnx")
NAMES = ["person", "bicycle", "car", "motorcycle", "bus", "truck", "van", "tricycle"]
COCO = {0: 0, 1: 1, 2: 2, 3: 3, 5: 4, 7: 5}
VIS = {0: 0, 1: 0, 2: 1, 3: 2, 4: 6, 5: 5, 6: 7, 7: 7, 8: 4, 9: 3}


def aerial_available():
    return AERIAL.is_file() and importlib.util.find_spec("onnxruntime") is not None


class Detector:
    def __init__(self, model):
        import numpy as np, cv2

        self.model = model
        if model in ("visdrone", "preview"):
            import onnxruntime as ort

            opts = ort.SessionOptions()
            opts.intra_op_num_threads = 3
            self.net = ort.InferenceSession(
                str(AERIAL if model == "visdrone" else "visdrone.onnx"),
                opts,
                providers=["CPUExecutionProvider"],
            )
        elif model == "yolox":
            self.net = cv2.dnn.readNetFromONNX(str(GENERAL))
            grid = []
            strides = []
            for s in (8, 16, 32):
                n = 416 // s
                grid.extend((x, y) for y in range(n) for x in range(n))
                strides.extend([s] * n * n)
            self.grid = np.array(grid)
            self.strides = np.array(strides)[:, None]
        else:
            raise ValueError("Unknown detector")

    def infer(self, image):
        import numpy as np, cv2

        h, w = image.shape[:2]
        aerial = self.model != "yolox"
        dim = 640 if self.model == "visdrone" else 384 if aerial else 416
        r = dim / max(h, w)
        dh, dw = max(1, int(h * r)), max(1, int(w * r))
        left, top = ((dim - dw) // 2, (dim - dh) // 2) if aerial else (0, 0)
        raw = np.full((dim, dim, 3), 114, np.uint8)
        raw[top : top + dh, left : left + dw] = cv2.resize(image, (dw, dh))
        if aerial:
            tensor = cv2.dnn.blobFromImage(raw, 1 / 255, swapRB=True)
            out = self.net.run(None, {"images": tensor})[0][0].T
            if out.shape[1] != 14:
                raise ValueError("Expected four XYXY values plus ten VisDrone classes")
            if self.model == "visdrone":
                center = out[:, :2] * dim
                half = out[:, 2:4] * dim / 2
                out[:, :4] = np.hstack((center - half, center + half))
            boxes = (out[:, :4] - [left, top, left, top]) / r
            scores = out[:, 4:]
            mapping = VIS
        else:
            self.net.setInput(cv2.dnn.blobFromImage(raw))
            out = self.net.forward().reshape(-1, 85)
            xy = (out[:, :2] + self.grid) * self.strides / r
            size = np.exp(out[:, 2:4]) * self.strides / r
            boxes = np.hstack((xy - size / 2, xy + size / 2))
            scores = out[:, 5:] * out[:, 4, None]
            mapping = COCO
        cls = scores.argmax(1)
        score = scores.max(1)
        out = []
        for i in np.where(score > 0.1)[0]:
            if cls[i] not in mapping:
                continue
            b = np.clip(boxes[i], 0, [w, h, w, h])
            if b[2] > b[0] and b[3] > b[1]:
                out.append((b, score[i], mapping[cls[i]]))
        return out

    def detect(self, image, tiles=1):
        import numpy as np, supervision as sv

        h, w = image.shape[:2]
        rows = []
        for iy in range(tiles):
            for ix in range(tiles):
                x = max(0, int((ix - 0.1) * w / tiles))
                y = max(0, int((iy - 0.1) * h / tiles))
                crop = image[
                    y : int((iy + 1.1) * h / tiles), x : int((ix + 1.1) * w / tiles)
                ]
                for b, c, k in self.infer(crop):
                    rows.append((b + [x, y, x, y], c, k))
        if not rows:
            return sv.Detections.empty()
        boxes, scores, classes = zip(*rows)
        return sv.Detections(
            xyxy=np.array(boxes, np.float32),
            confidence=np.array(scores, np.float32),
            class_id=np.array(classes, int),
        ).with_nms(0.45)
