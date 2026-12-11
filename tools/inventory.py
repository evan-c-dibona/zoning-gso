# tools/inventory.py
from pathlib import Path
from lib.config import Config

def register( sub ):
    p = sub.add_parser("inventory",
                       help = "Lets you know what you're missing.",
                       description = "" )
    p.set_defaults( run=run )

def itemize_minutes( pth ):
    mlist = []
    return mlist

def run( args ):
    print( Config.data )
    # print( "Collection of minutes:\n", Path("minutes").glob('*.pdf') )
    # print( "Cases concluded in these files: \t" )
    # print( "" )
    return 0 
