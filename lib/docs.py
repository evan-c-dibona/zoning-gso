# lib/docs.py

from pathlib import Path
import fitz
import re

def find_vote(): 
  return ( 4, 4 )

extractors = {
  "vote":     find_vote,
}

def match_broken_case_nos( tl, bl ):
    match_count = [ len( variant.findall( tl ) ) for variant in Patterns.z_variants ]
    if sum( match_count ) != (len( Patterns.z_variants ) * match_count[-1]):
        tl = tl + bl[:10]

    return Patterns.z_variants[3].findall(tl)


def pdfs( mdir ):
  paths = Path( mdir ).glob( '*.pdf' )
  pdfs = [ str(p) for p in paths ]
  return pdfs

class Docs:
  def __init__( self, agendas = None, minutes = None, reports = None, \
    fields = None ):
    self.fields = fields if fields is not None else []
    self.agendas = pdfs( agendas ) if agendas is not None else []
    self.minutes = pdfs( minutes ) if minutes is not None else []
    self.reports = pdfs( reports ) if reports is not None else []

    self.patterns = {
        'zcase_variants': [
            re.compile( r"\bZ-(?=\d|$)" ),
            re.compile( r"Z-\d{2}\b" ),
            re.compile( r"Z-\d{2}-\d{2}" ),
            re.compile( r"Z-\d{2}-\d{2}-\d{3}\b" )
        ],
        'zoning_case':    re.compile( r"Z-\d{2}-\d{2}-\d{3}\b",         re.IGNORECASE ),
        'planning_case':  re.compile( r"\bPL\(P\)\s*(\d{2})-(\d{2})\b", re.IGNORECASE ),
        'zr':             re.compile( r"zoning request", re.IGNORECASE ),
        'vote_axn':       re.compile( r"the commission vote", re.IGNORECASE ),
        'regarding':      re.compile( r"regarding item", re.IGNORECASE ),
    }


def iter_pdf_lines( paths, skip ):
    for path in paths:
        with fitz.open( path ) as doc:
            lines = []
            for page in doc:
                lines.extend( page.get_text().split('\n')[skip:] )
            for line_no, line in enumerate( lines ):
                yield Path( path ).name, line_no, line, lines

# def run, subfunction for parse_minutes
