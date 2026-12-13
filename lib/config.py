# lib/config.py

from pathlib import Path

class Config:
    project =   str( Path(__file__).resolve().parent.parent             )
    data =      str( Path("~/data/small-test").expanduser().resolve()   )
