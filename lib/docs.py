# lib/docs.py

from nltk.tokenize import sent_tokenize
from nltk.tokenize import word_tokenize
from dataclasses import dataclass
from dataclasses import asdict
from lib.config import Config
from nltk.tag import pos_tag
from pathlib import Path
import calendar
import fitz
import json
import re

@dataclass
class Person:
  first:  str = ""
  last:   str = ""
  title:  str = ""
  prefix: str = ""
  job:    str = ""

def pdfs( mdir ):
  # Minutes needs a fx'n to process and sort the filenames. 
  # The names must be stripped of excess text, sorted by the date,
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
    # These bits of state need to be abstracted to account for
    # other document schemes being folded in. 
    self.opposition_text = ""
    self.staff_speakers = []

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

  def _get_names( self, text, not_these = [] ):
    names = []
    tokens = word_tokenize( text )
    tagged = pos_tag( tokens )
    name = []
    is_name = False
    for t in tagged:
      pos = t[1]
      w = t[0]
      if ('NNP' in pos):
        name.append( w )
        is_name = True
      else:
        if name:
          names.append( name )
          name = []
        is_name = False
    def filter_names( names ):
      remove = [ 
        "oppos", "commission", "garden", "\u2019", "road", "llc",
        "department", "greensboro", "boulevard", "rm", "z-", "national", 
        'drive', 'ridge', 'withstand', 'city', 'council', 
      ]
      months =        list( calendar.month_name[1:] )
      months.extend(  list( calendar.month_abbr[1:] ) )
      names_out = []
      for name in names:
        keep = True
        for rword in remove:
          for tok in name:
            if rword in tok.lower():
              keep = False
            elif len( tok ) < 2:
              keep = False
        if keep:
          for month in months:
            for tok in name:
              if month.lower() == tok.lower().strip():
                keep = False
          if 'LL' in name: keep = False
        if (keep and not_these):
          for person in not_these:
            for tok in name:
              if    person.first.lower() in name:
                keep = False
              elif  person.last.lower()  in name:
                keep = False
        if keep: names_out.append( name )
        print( names_out )
        """
        Alright, new strategy. I need two passes. Get each name which leads with Mr. or Ms. or Mrs., 
        filter out the staff names, 
        then match on the previous entries. Trying to assemble complete names
        """
      return names_out

    names = filter_names( names )
    return names

  def _get_staff_names( self, text ):
    def sep_names( text ):
      sep = re.compile( r"\s*(?:,|;|\band\b)\s*" )
      names = sep.split( text )
      names = [ name.strip(' .') for name in names if name.strip(' .') ]
      return names
    def list_staff( text ):
      sepd_names = []
      for s in sent_tokenize( text ):
        if ("Commission members present were" in s):
          s = s.split("Commission members present were")[1]
          sepd_names.extend( sep_names(s) )
        if ("Present for City staff") in s:
          s = s.replace( 'Present for City staff were', '' )
          sepd_names.extend( sep_names(s) )
      return sepd_names
    # Need a specialized function for matching  these titles
    staff = []
    for s in list_staff( text ):
      parts = s.split(' ')
      person = Person()
      if "Vice Chair" in s:
        person.title = "Vice Chair"
        parts = parts[2:]
      elif "Chair" in s:
        person.title = "Chair"
        parts = parts[1:]
      elif ('(' in s) and (')' in s):
        person.job = re.compile(r"\(([^)]*)\)").search( s ).group(1)
        n_parts = []
        for el in parts:
          if not '(' in el:
            n_parts.append( el )
          else:
            break
        parts = n_parts
      elif ('jr' in s.lower()) or ('sr' in s.lower()):
        n_parts = []
        for el in parts:
          if not (('jr' in el.lower()) or ('sr' in el.lower())):
            n_parts.append( el )
          else:
            person.prefix = el
        parts = n_parts
      person.first = parts[0]
      person.last = parts[-1]
      staff.append( person )
    return staff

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
        self.meeting_opening += text
      elif 'oppos' in self.cur_heading.lower():
        self.opposition_text += text

      if ('mentions' in self.fields) and found_cases:
        table = self._incr_mentions( table, found_cases )
      if "vote" in self.fields:
        table = self._get_vote( table, line_no, text, lines )

      if line_no == (len(lines)-1):
        staff_names = self._get_staff_names( self.meeting_opening )
        print(f"---- {filename} ----")
        opp_names = self._get_names( self.opposition_text, not_these = staff_names )

        # Housekeeping before next document.
        self.cur_heading = ""
        self.context = ""
        self.staff_speakers = []
        self.opposition_text = ""
        self.meeting_opening = ""

    return table

