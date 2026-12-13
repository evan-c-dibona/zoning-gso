# tools/inventory.py
from pathlib import Path
from lib.config import Config
import sys
import json
import fitz
import re

def register( sub ):
    p = sub.add_parser("inventory",
                       help = "Lets you know what you're missing.",
                       description = "" )
    p.set_defaults( run=run )

def minutes_files():
    mlist = []
    mfiles = Path(Config.data + "/minutes").glob('*.pdf')
    for mf in mfiles:
        mlist.append( str(mf) )
    return mlist

def get_lines( doc_str ): # factor as much of this out as possible to a lib.
    lines = []
    with fitz.open( doc_str ) as mpdf:
        for page in mpdf:
            txt = page.get_text()
            print( ">>>", lines )
            lines.extend( txt.split('\n')[3:] )
    return lines

def locate_split_terms( variants ):
    match_count = [ 0 ] * len( variants )
    for mdoc in minutes_files():
        lines = get_lines(mdoc)
        line_no = 0
        for line in lines:
            line_no += 1
            for variant_no, variant in enumerate( variants ):
                case_match = variant.findall( line )
                match_count[ variant_no ] += len( case_match )
            if sum(match_count) != ( 4 * match_count[3] ):
                print( Path( mdoc ).name, line_no, match_count, "\n  " + line )
                match_count = [ 0, 0, 0, 0 ]
    print(match_count)
    return 0

def run( args ):
    locate_split_terms([
        re.compile( r"\bZ-(?=\d|$)" ),
        re.compile( r"Z-\d{2}\b" ),
        re.compile( r"Z-\d{2}-\d{2}" ),
        re.compile( r"Z-\d{2}-\d{2}-\d{3}\b" )
    ])
    return 0 
