"""Download or verify the exact public GEO inputs used for the pilot."""
import argparse
import json
from tempfile import NamedTemporaryFile
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from cohorts import DATA, ROOT, file_hash


def fetch(verify_only):
    DATA.mkdir(exist_ok=True)
    sources = json.loads((ROOT / "protocols" / "sources.json").read_text())
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=Retry(
        total=4, backoff_factor=0.5, status_forcelist=[429, 500, 502, 503, 504])))
    for item in sources:
        path = DATA / item["filename"]
        if path.is_file() and file_hash(path) == item["sha256"]:
            print("Verified", path.name)
            continue
        if verify_only or path.exists():
            raise ValueError(f"Missing or mismatched input {path}. Inspect before replacing it.")
        with session.get(item["url"], stream=True, timeout=(15, 90)) as response:
            response.raise_for_status()
            with NamedTemporaryFile(dir=DATA, delete=False) as f:
                tmp = Path(f.name)
                try:
                    for chunk in response.iter_content(1024 * 1024):
                        f.write(chunk)
                    f.flush()
                    if file_hash(tmp) != item["sha256"]:
                        raise ValueError(f"The public archive changed for {path.name}")
                    tmp.replace(path)
                finally:
                    tmp.unlink(missing_ok=True)
        print("Downloaded", path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true")
    fetch(parser.parse_args().verify_only)
