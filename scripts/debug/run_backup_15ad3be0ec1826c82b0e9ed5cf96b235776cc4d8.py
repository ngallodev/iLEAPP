#!/usr/bin/env python3

from pathlib import Path
import runpy
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
INPUT_PATH = r"E:\Backup\15ad3be0ec1826c82b0e9ed5cf96b235776cc4d8"
OUTPUT_PATH = REPO_ROOT / "_debug_output" / "backup_15ad3be0ec1826c82b0e9ed5cf96b235776cc4d8"
ITUNES_PASSWORD = "sk8orD1E"

OUTPUT_PATH.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO_ROOT))
sys.argv = [
    "ileapp.py",
    "-t",
    "itunes",
    "-i",
    INPUT_PATH,
    "-o",
    str(OUTPUT_PATH),
    "-tz",
    "UTC",
    "--itunes_password",
    ITUNES_PASSWORD,
]

runpy.run_path(str(REPO_ROOT / "ileapp.py"), run_name="__main__")
