"""Local research acquisition only. Stanford SDD, CC BY-NC-SA 3.0."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests, zipfile, io, sys, collections

root = Path("datasets/raw")
root.mkdir(parents=True, exist_ok=True)


def fetch(pair):
    name, kind = pair
    dest = root / (name + (".mov" if kind == "videos" else ".txt"))
    if not dest.exists():
        key = (
            kind
            + "%2F"
            + name[:-1]
            + "%2Fvideo"
            + name[-1]
            + "%2F"
            + ("video.mov" if kind == "videos" else "annotations.txt")
        )
        url = (
            "https://api.kaggle.com/v1/datasets/download/brendanalvey/stanford-drone-dataset/"
            + key
        )
        r = requests.get(url, timeout=120)
        r.raise_for_status()
        data = r.content
        if data.startswith(b"PK"):
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                data = z.read(z.namelist()[0])
        assert not data.startswith(b"<")
        dest.write_bytes(data)
    if kind == "annotations":
        rows = [r.split() for r in dest.read_text().splitlines()]
        print(
            name,
            len(rows),
            max(int(r[5]) for r in rows),
            collections.Counter(r[-1] for r in rows if int(r[5]) < 750 and r[6] == "0"),
            flush=True,
        )
    else:
        print(name, dest.stat().st_size, flush=True)


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as pool:
        for job in [pool.submit(fetch, (s, sys.argv[1])) for s in sys.argv[2:]]:
            try:
                job.result()
            except Exception as e:
                print(str(e)[:120])
