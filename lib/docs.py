# lib/docs.py

from nltk.tokenize import sent_tokenize
from dataclasses import dataclass
from lib.config import Config
from pathlib import Path
import fitz
import json
import re

@dataclass
class Person:
  first =  ""
  last =   ""
  title =  ""
  prefix = ""
  job =    ""


def find_vote(): 
  return ( 4, 4 )

extractors = {
  "vote":     find_vote,
}


def pdfs( mdir ):
  paths = sorted( Path( mdir ).glob( '*.pdf' ) )
  pdfs = [ str(p) for p in paths ]
  return pdfs

class Docs:
  def __init__( self, agendas = None, minutes = None, reports = None, \
    fields = None ):
    self.fields = fields if fields is not None else []
    self.agendas = pdfs( agendas ) if agendas is not None else []
    self.minutes = pdfs( minutes ) if minutes is not None else []
    self.reports = pdfs( reports ) if reports is not None else []

    self.cur_case = ""
    self.cur_heading = ""
    self.context = ""
    self.meeting_opening = ""
    self.staff_speakers = []
    self.ary = []

    self.patterns = {
      'z_variants': [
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
      'paren':          re.compile( r"\([^)]*\)" ),
      'punct':          re.compile( r"[^\w\s]" ),
    }

  def _iter_lines( self, paths, skip ):
    for path in paths:
      with fitz.open( path ) as doc:
        lines = []
        for page in doc:
          lines.extend( page.get_text().split('\n')[skip:] )
        for line_no, line in enumerate( lines ):
          yield Path( path ).name, line_no, line, lines

  def _found_case_nos( self, line_no, lines ):
    tl = lines[line_no]
    bl = lines[line_no + 1] if ( len(lines)-1 > line_no ) else ""

    match_count = [ 
      len( variant.findall( tl ) ) for variant in self.patterns['z_variants']
    ]
    if sum( match_count ) != \
      (len( self.patterns['z_variants'] ) * match_count[-1]):
      tl = tl + bl[:10]

    return self.patterns['z_variants'][3].findall(tl)

  def _incr_mentions( self, table, cases ):
    for case_no in cases:
      if case_no in table:
        if 'mentions' in table[case_no]:
          table[case_no]['mentions'] += 1
        else:
          table[case_no]['mentions'] = 1
    return table
  
  def _add_row_if( self, table, case_nos ):
    if case_nos:
      for case_no in case_nos:
        table.setdefault( case_no, {} )
    return table

  def _zoning_hearing_open( self, line ):
    zoning_match =   self.patterns['zoning_case'].search( line )
    planning_match = self.patterns['planning_case'].search( line )
    zr_match =       self.patterns['zr'].search( line )
    if zr_match:
      if zoning_match and planning_match:
        return True 
      if zoning_match:
        return True
    return False

  def _update_heading( self, text ):
    for term in Config.headings:
      if term.lower() in text.lower():
        if len(term) <= len(text) < len(term) * 2:
          if text[:2].lower() != text[:2]:
            s = self.patterns['paren'].sub( "", text )
            s = self.patterns['punct'].sub( "", s )
            self.cur_heading = s.strip()

  def _update_case( self, text, found_cases ):
    if self._zoning_hearing_open( text ):
      self.cur_case = self.patterns['zoning_case'].search( text ).group() 

    if self.patterns['regarding'].search( text ) and self.patterns['zoning_case'].search( text ):
      self.cur_case = self.patterns['zoning_case'].search( text ).group()

    self._update_heading( text )

    return None

  def _get_staff_names( self, text ):
    def sep_names( text ):
      sep = re.compile( r"\s*(?:,|;|\band\b)\s*" )
      names = sep.split( text )
      for i, name in enumerate(names):
        names[i] = name.strip()
      return names
    def list_staff( text ):
      sepd_names = []
      for i, s in enumerate( sent_tokenize( text ) ):
        if ("ommission members present were" in s):
          s = s.split("ommission members present were")[1]
          sepd_names.extend( sep_names(s) )
        if ("resent for City staff") in s:
          s = s.replace( 'Present for City staff were', '' )
          sepd_names.extend( sep_names(s) )
      return sepd_names
    # Need a specialized function for matching  these titles
    for s in list_staff( text ):
      if "Vice Chair" in s:
        vc = Person( 
          title = s.split()[0],
          first = s.split()[1],
          last = s.split()[2] )
        print( vc )
      elif "Chair" in s:
        print( "Chair".ljust(12), s )

    return []

  def _get_vote( self, table, line_no, text, lines ):
    axn_match = self.patterns['vote_axn'].search( text )
    if axn_match and self.cur_case:
      vote_match = re.compile(r"(\d+)\s*-\s*(\d+)").search( text )
      yays = int( vote_match.group(1) )
      nays = int( vote_match.group(2) )
      table[ self.cur_case ]['vote'] = (
        yays, nays, yays/(yays + nays)
      )
      spread = "".join( lines[line_no-20:line_no] )
      top  = spread.find(self.cur_case)
      if top > -1:
        spread = spread[top:]
      if ('zoning' in spread) and ('annex' not in spread):
        self.cur_case = ""
    return table

  def scrape( self ):
    table = {}
    for filename, line_no, text, lines in self._iter_lines( self.minutes, 3 ):
      found_cases = self._found_case_nos( line_no, lines )
      table = self._add_row_if( table, found_cases )
      self._update_case( text, found_cases )

      if not self.cur_heading:    # Opening of the Meeting
        self.meeting_opening = self.meeting_opening + text
      if "opposition" in self.cur_heading.lower():
        tup = (self.cur_case, self.cur_heading)
        if tup not in self.ary:
          self.ary.append( tup )

      if ('mentions' in self.fields) and found_cases:
        table = self._incr_mentions( table, found_cases )
      if "vote" in self.fields:
        table = self._get_vote( table, line_no, text, lines )

      if line_no == (len(lines)-1):
        # Housekeeping at the end of the file.
        print( json.dumps( self._get_staff_names(self.meeting_opening) ) )

        self.cur_heading = ""
        self.staff_speakers = []
        self.meeting_opening = ""

    return table

