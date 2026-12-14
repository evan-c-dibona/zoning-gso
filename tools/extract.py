# tools/extract.py
from pathlib import Path
from lib.config import Config
import sys
import json
import fitz
import re
from lib import helpers
from lib.docs import Docs 

def register( sub ):
    p = sub.add_parser("extract",
                       help = "Getting the data I need.",
                       description = "" )
    p.set_defaults( run=run )

def zoning_hearing_open( line ):
    zoning_match =   Patterns.zoning_case.search( line )
    planning_match = Patterns.planning_case.search( line )
    zr_match =       Patterns.zr.search( line )
    if zr_match:
        if zoning_match and planning_match:
            return True 
        if zoning_match:
            return True
    return False

def id_heading( text ):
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

def run( args ):

    docs = Docs( minutes = Config.data + '/minutes' )

    print( docs.patterns )

    #######################
    """ old code: 

    for filename, line_no, text, lines in helpers.iter_pdf_lines( minutes_files(), 3 ):

        if zoning_hearing_open( text ):
            state['case'] = Patterns.zoning_case.search( text ).group() 
            state['context'] = 'zoning hearing'
            print( "##", state['case'] )

        if Patterns.regarding.search( text ) and Patterns.zoning_case.search( text ):
            state['case'] = Patterns.zoning_case.search( text ).group()
            print( "##", state['case'] )
        
        axn_match = Patterns.vote_axn.search( text )
        if axn_match:
                vote_match = re.compile(r"(\d+)\s*-\s*(\d+)").search( text )
                print( "  >", state['case'], 
                      vote_match.group(1),
                      vote_match.group(2)
                )

    """
    #######################

    return 0 
