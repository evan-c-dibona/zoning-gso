# tools/extract.py
from pathlib import Path
from lib.config import Config
import sys
import json
import fitz
import re
from lib import helpers

class Patterns:
    z_variants = [
        re.compile( r"\bZ-(?=\d|$)" ),
        re.compile( r"Z-\d{2}\b" ),
        re.compile( r"Z-\d{2}-\d{2}" ),
        re.compile( r"Z-\d{2}-\d{2}-\d{3}\b" )
    ]
    zoning_case   = re.compile( r"Z-\d{2}-\d{2}-\d{3}\b",         re.IGNORECASE )
    planning_case = re.compile( r"\bPL\(P\)\s*(\d{2})-(\d{2})\b", re.IGNORECASE )
    zr            = re.compile( r"zoning request", re.IGNORECASE )
    vote_axn      = re.compile( r"the commission vote", re.IGNORECASE )
    regarding     = re.compile( r"regarding item", re.IGNORECASE )

#class State:
    # each of these functions become methods. 
    # Update state according to several rules. 
    # Look at what I've put in run right now too. 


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
    match_count = [ len( variant.findall( tl ) ) for variant in Patterns.z_variants ]
    if sum( match_count ) != (len( Patterns.z_variants ) * match_count[-1]):
        tl = tl + bl[:10]

    return patterns[3].findall(tl)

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
        'context': "",
        'case': "",
    }

    for filename, line_no, text, lines in helpers.iter_pdf_lines( minutes_files(), 3 ):

        if zoning_hearing_open( text ):
            state['case'] = Patterns.zoning_case.search( text ).group() 
            state['context'] = 'zoning hearing'
            print( "##", state['case'] )

        if Patterns.regarding.search( text ) and Patterns.zoning_case.search( text ):
            state['hearing'] = Patterns.zoning_case.search( text ).group()
            print( "##", state['case'] )

        # The two if-statements above must be condensed into a single method for the state machine. 
        # for the purpose of matching on current zoning hearing case number
        # Now I just need to have a state value for each case so that only the last reference to voting sticks. 

        
        axn_match = Patterns.vote_axn.search( text )
        if axn_match:
                vote_match = re.compile(r"(\d+)\s*-\s*(\d+)").search( text )
                print( "  >", state['case'], 
                      vote_match.group(1),
                      vote_match.group(2)
                )


    return 0 
