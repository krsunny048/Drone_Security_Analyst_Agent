"""Build local handoff archives using explicit allowlists."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from tempfile import TemporaryDirectory
import subprocess,sys,os

runtime="aerial.py detectors.py app.py analyst.py lab.py intelligence.py vision.py policies.py requirements.txt dist Dockerfile .dockerignore docker-compose.yml".split()
presentation="Sentinel-AI-Report.pdf Sentinel-AI-Report.docx Walkthrough-visuals.mp4 Record.cmd record_server.py recorder.html PRESENTATION.md dashboard.png comparison.png patrol.png lab.png".split()
source=runtime+presentation+"""docs experiments README.md AGENTS.md PLAN.md Start-Sentinel.cmd
main.tsx Map.tsx index.html style.css tsconfig.json package.json package-lock.json
test_aerial.py benchmark_aerial.py aerial_report.py sdd_fetch.py aerial_smoke.mjs test_extended.py test_patrol.py conftest.py experiment.py smoke.mjs report.py verify-recording.mjs
capture.mjs requirements-video.txt requirements-test.txt download_model.py .env.example
.gitignore vercel.config.example.json package_release.py""".split()

for name,files in [("Presentation",presentation),("Frontend",["dist","vercel.config.example.json"]),("Source",source),("Deploy",runtime+["docs/DEPLOYMENT.md"])]:
    path=Path("Sentinel-"+name+".zip")
    with ZipFile(path,"w",ZIP_DEFLATED) as archive:
        for f in map(Path,files):
            for item in (f.rglob("*") if f.is_dir() else [f]):
                if item.is_file():
                    archive.write(item,item.relative_to("dist") if name=="Frontend" and f.name=="dist" else item)
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        assert not any(n.endswith((".sqlite",".onnx",".env")) for n in archive.namelist())
        print(path,path.stat().st_size)
        if name=="Deploy":
            with TemporaryDirectory() as root:
                archive.extractall(root)
                env=os.environ.copy()
                for key in ["GEMINI_API_KEY","SENTINEL_DB","ENABLE_VIDEO"]:env.pop(key,None)
                subprocess.run([sys.executable,"-c","""
import app
app.setup()
assert not app.settings()["video"] and not app.settings()["gemini"]
rid=app.create(app.Run())["id"]
with app.database(True) as db:
    for _ in range(23):app.step(db,app.lookup(db,rid))
assert len(app.read(rid)["alerts"])==2
assert len(app.search(rid,"truck",None,None,-1,50)["items"])==9
assert app.ask(rid,app.Question(question="Did a vehicle return?"))["refs"]
assert app.Path("dist/index.html").exists()
assert len(app.app.openapi()["paths"])>=20
print("Clean deployment package passed")
"""],cwd=root,env=env,check=True)
