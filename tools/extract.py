# tools/extract.py
from pathlib import Path
from lib.config import Config
import sys
import json
import fitz
import re
from lib import helpers

def register( sub ):
    p = sub.add_parser("extract",
                       help = "Getting the data I need.",
                       description = "" )
    p.set_defaults( run=run )

def minutes_files():
    mlist = []
    mfiles = Path(Config.data + "/minutes").glob('*.pdf')
    for mf in mfiles:
        mlist.append( str(mf) )
    return mlist

def case_nos_found( tl, bl ):
    patterns = [
        re.compile( r"\bZ-(?=\d|$)" ),
        re.compile( r"Z-\d{2}\b" ),
        re.compile( r"Z-\d{2}-\d{2}" ),
        re.compile( r"Z-\d{2}-\d{2}-\d{3}\b" )
    ]

    match_count = [ len( variant.findall( tl ) ) for variant in patterns ]
    if sum( match_count ) != (len( patterns ) * match_count[-1]):
        tl = tl + bl[:10]

    return patterns[3].findall(tl)

def zoning_hearing_open( line ):
    patterns = [
        re.compile( r"Z-\d{2}-\d{2}-\d{3}\b", re.IGNORECASE )      # Zoning case number. 
        re.compile( r"\bPL\(P\)\s*(\d{2})-(\d{2})\b", re.IGNORECASE )           # Planning case number
    ]

    return False

def id_heading( text ):
    # Turn this into an object with methods. It contains the improvised DOM
    # primary headings appear to be in all caps with colons at the end. 
    known_headings = [
        r"ACKNOWLEDGEMENT OF ABSENCES",
        r"APPROVAL OF MEETING MINUTES",
        r"Motion",
        r"WITHDRAWALS OR CONTINUANCE",
        r"PUBLIC HEARINGS",
        r"EXPEDITED AGENDA",
        r"REGULAR AGENDA",
        r"Commission Motion", 
        r"COMMISSION MOTION", 

    ]
    for known_heading in known_headings:
        found_heading = re.compile( known_heading ).search( text ) 
        if found_heading:
            return found_heading
    return ""

def structure( text ):
    return ""

def run( args ):
    case_refs = {}
    state = {
        'current heading': ""
    }

    top_line = ""
    bot_line = ""
    for filename, line_no, text in helpers.iter_pdf_lines( minutes_files(), 3 ):
        top_line = bot_line
        bot_line = text

        if zoning_hearing_open( text ):
            print( zoning_hearing_open( text ) )


    return 0 
