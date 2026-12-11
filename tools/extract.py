# tools/extract.py
from pathlib import Path

def register( sub ):
    p = sub.add_parser("extract",
                       help = "Gets data from raw PDFs for model.",
                       description = "" )
    p.set_defaults( run=run )

def run( args ):
    print( "running extraction...", "\n\t...not yet." )
    return 0 
