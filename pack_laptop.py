"""Assemble a private laptop transfer. Do not use this ZIP for public distribution."""
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED, ZIP_DEFLATED
import subprocess,sys,tempfile,os
import aerial

os.chdir(Path(__file__).resolve().parent)
subprocess.run([sys.executable,"package_release.py"],check=True)
extras=["Setup-Windows.cmd","TRANSFER.md","pack_laptop.py","yolox_tiny.onnx","aerial11.onnx","visdrone.onnx","datasets/videos/LICENSE.md"]
for key,(_,scene) in aerial.DEMOS.items():
    extras.extend([aerial.clip(key).with_suffix(ext) for ext in (".mp4",".jpg",".json")])
    extras.extend([aerial.csv_path(key),aerial.ROOT/"raw"/(scene+".txt")])
target=Path("Sentinel-Laptop.zip")
with ZipFile("Sentinel-Source.zip") as src, ZipFile(target,"w",ZIP_DEFLATED) as out:
    for name in src.namelist():
        out.writestr(name,src.read(name))
    for item in map(Path,extras):
        out.write(item,compress_type=ZIP_STORED if item.suffix==".mp4" else ZIP_DEFLATED)
with ZipFile(target) as z, tempfile.TemporaryDirectory() as tmp:
    assert z.testzip() is None
    z.extractall(tmp)
    subprocess.run([sys.executable,"download_model.py"],cwd=tmp,check=True)
    subprocess.run([sys.executable,"-c","import aerial,app;app.setup();assert all(x['ready'] for x in aerial.catalog());assert app.create(app.Run())['frames'];print('Extracted archive passed')"],cwd=tmp,check=True)
print(target,target.stat().st_size)

