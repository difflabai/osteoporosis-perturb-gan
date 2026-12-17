"""Use the same cell model with 10 µM prompts. Never refit it on this screen."""

import argparse
import sys
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from library import HERE, ROOT, emit

sys.path.insert(0, str(ROOT / "wider_tests"))
import vectors as engine

NAME = "bone_library"


@contextmanager
def library_inputs():
    # All three profiles still come from the original frozen cell state.
    with patch.multiple(engine, HERE=HERE, D=NAME, emit=emit):
        yield


def features():
    with library_inputs():
        return engine.features()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cache", type=Path)
    p.add_argument("--device", default="cuda:0")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.cache:
        sys.path[:0] = [str(engine.CODE / "cell_state"), str(engine.CODE)]
        with library_inputs():
            engine.acquire(a.cache / NAME, a.device, a.check)
    print(NAME, {k: v.shape for k, v in features().items()})
