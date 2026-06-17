#!/usr/bin/env python3

from pathlib import Path
import pdb
import runpy
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

pdb.run(
    "runpy.run_path(str(REPO_ROOT / 'ileappGUI.py'), run_name='__main__')",
    globals(),
    locals(),
)
