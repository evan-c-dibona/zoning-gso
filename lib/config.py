# lib/config.py

from pathlib import Path

class Config:
    project = Path(__file__).resolve().parent.parent
    data = Path("~/data/small-test").expanduser().resolve()
