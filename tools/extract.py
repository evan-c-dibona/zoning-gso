# tools/extract.py
from lib.config import Config
from lib.docs import Docs 
from pathlib import Path
import json
import fitz
import sys
import re

def register( sub ):
    p = sub.add_parser("extract",
                       help = "Getting the data I need.",
                       description = "" )
    p.set_defaults( run=run )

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

    docs = Docs( 
      minutes = Config.data + '/minutes', 
      fields = [ 'mentions', 'vote' ]
    )

    table = docs.scrape()
#    print( json.dumps( docs.ary, indent = 2 ) )
#    print( json.dumps( table, indent = 2 ) )

    #######################
    """ old code: 

    for filename, line_no, text, lines in helpers.iter_pdf_lines( minutes_files(), 3 ):


    """
    #######################

    return 0 
