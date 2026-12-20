from pathlib import Path
import hashlib, urllib.request

models = {
    "yolox_tiny.onnx": (
        "https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_tiny.onnx",
        "427cc366d34e27ff7a03e2899b5e3671425c262ea2291f88bb942bc1cc70b0f7",
    ),
    "aerial11.onnx": (
        "https://huggingface.co/EdgeFirst/visdrone-yolo11-det/resolve/main/640/onnx/visdrone-yolo11n-det-fp32-640.onnx",
        "21bd4720bae3c3fc8e5fc7e836fe5500a60d5d409c69a17dcd304c18711df305",
    ),
    "visdrone.onnx": (
        "https://huggingface.co/ander-alvarez/visdrone-yolo9-preview/resolve/main/visdrone.onnx",
        "717b44d17cf6d20c2cad643025c900da953f26a28c10bb2c7e399e4cce0fc3c8",
    ),
}
for filename, (url, digest) in models.items():
    path = Path(filename)
    if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == digest:
        continue
    data = urllib.request.urlopen(url, timeout=300).read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected model checksum: " + filename)
    path.write_bytes(data)
