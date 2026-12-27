"""Public demo runs only the built-in design, one isolated batch at a time."""
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Lock

import requests

ROOT = Path(__file__).resolve().parents[1]
URL = "https://github.com/openrocket/openrocket/releases/download/release-24.12/OpenRocket-24.12.jar"
DIGEST = "4959b72f52f5f607941e9722abbb7b7f0c4a38ebbbf84204a329db9f31c4f897"
_slot = Lock()
_cache = TemporaryDirectory(prefix="rocket-demo-")


def read_batch(path):
    with gzip.open(path, "rt", encoding="utf8") as stream:
        return json.load(stream)


def _jar():
    path = Path(_cache.name) / "OpenRocket-24.12.jar"
    if path.exists():
        return path
    digest = hashlib.sha256()
    part = path.with_suffix(".part")
    with requests.get(URL, stream=True, timeout=(5, 20)) as response, part.open("wb") as out:
        response.raise_for_status()
        for chunk in response.iter_content(256 * 1024):
            if out.tell() + len(chunk) > 83149098:
                raise ValueError("Unexpected JAR size")
            digest.update(chunk)
            out.write(chunk)
    if digest.hexdigest() != DIGEST:
        raise ValueError("OpenRocket release verification failed")
    part.replace(path)
    return path


def simulate(config):
    if not _slot.acquire(blocking=False):
        return None
    try:
        with TemporaryDirectory() as folder:
            output = Path(folder) / "results.gz"
            subprocess.run([sys.executable, "-m", "rocket_risk.demo_worker", str(output), str(_jar())],
                           input=json.dumps(config, allow_nan=False), text=True, cwd=ROOT,
                           timeout=90, check=True)
            return read_batch(output)
    finally:
        _slot.release()
