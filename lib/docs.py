# lib/docs.py

from nltk.tokenize import sent_tokenize
from nltk.tokenize import word_tokenize
from dataclasses import dataclass
from dataclasses import asdict
from lib.config import Config
from datetime import datetime
from pathlib import Path
import calendar
import time
import fitz
import json
import re

def combine_if_new( ary, el ):
  if not el in ary: ary.append( el )

@dataclass
class Person:
  first:  str = ""
  last:   str = ""
  title:  str = ""
  job:    str = ""
  prefix: str = ""
  suffix: str = ""

def minutes_filed_date( path ):
  name = Path( path ).stem
  # YYYY-MM-DD
  date_m = re.search( r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)", name )
  if date_m:
    y, m, d = map( int, date_m.groups() )
    return datetime( y, m, d )
  # YYYYMMDD
  date_m = re.search( r"(?<!\d)(\d{4})(\d{2})(\d{2})(?!\d)", name )
  if date_m:
    y, m, d = map( int, date_m.groups() )
    return datetime( y, m, d )
  # MM-DD-YY
  date_m = re.search( r"(?<!\d)(\d{2})-(\d{2})-(\d{2})(?!\d)", name )
  if date_m:
    m, d, yy = map( int, date_m.groups() )
    return datetime( 2000 + yy, m, d )

  raise ValueError( f"No date found in this filename: {name}" )



def pdfs( fdir ):
  paths = [ str(p) for p in Path( fdir ).glob( '*.pdf' ) ]
  if 'minutes' in fdir:
    paths = sorted( paths, key = minutes_filed_date )
  else:
    paths = sorted( paths )
  return paths

class Docs:
  def __init__( self, agendas = None, minutes = None, reports = None, \
    fields = None ):
    self.fields = fields if fields is not None else []
    self.agendas = pdfs( agendas ) if agendas is not None else []
    self.minutes = pdfs( minutes ) if minutes is not None else [] 
    self.reports = pdfs( reports ) if reports is not None else []

    self.cur_heading = ""
    self.context = ""
    self.meeting_opening = ""
    self.cur_case = ""
    # These bits of state need to be abstracted to account for
    # other document schemes being folded in. 
    self.staff_speakers = []
    self.bold_spans = []
    self.case_stack = []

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
      'grant_contin':   re.compile( 
                          r"\bgrant\w*(?:\W+\w+){0,4}\W+continuance\b"
                          r"|\bcontinuance\b(?:\W+\w+){0,4}\W+grant\w*",
                          re.IGNORECASE),
    }

  def _iter_lines( self, paths, skip ):
    for path in paths:
      with fitz.open( path ) as doc:
        lines = []
        for page in doc:
          lines.extend( page.get_text().split('\n')[skip:] )
        for line_no, line in enumerate( lines ):
          yield Path( path ), line, line_no, lines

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
        table[case_no]['mentions'] += 1
    return table
  
  def _add_row_if( self, table, case_nos ):
    if case_nos:
      for case_no in case_nos:
        table.setdefault( case_no, {} )
        for field in self.fields:
          if field == "mentions" or field == "opponents":
            table[ case_no ].setdefault( field, 0 )
          elif  field == "vote": 
            table[ case_no ].setdefault( field, [] )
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

  def _update_cur_case( self, text ):

    relevant_headings = [
      "In Support",
      "Opposition",
      "WITHDRAWALS OR CONTINUANCE",
    ]

    zc = self.patterns[ 'zoning_case' ].search( text )
    pc = self.patterns['planning_case'].search( text )
    zr = self.patterns[     'zr'      ].search( text )
    reg =self.patterns[  'regarding'  ].search( text )

    if zc or pc:
      if zc: zc = zc.group()
      if pc: pc = pc.group()
      if zc:
        if self.case_stack[-1] != "X":
          for heading in relevant_headings:
            if self.cur_heading.lower().strip() == heading.lower():
              self.cur_case = self.case_stack.pop()
              self.case_stack.append( "X" )
        if reg:
          if zc:
            self.cur_case = zc
        if zr:
          self.cur_case = zc
      if pc:
        if reg:
          if pc:
            self.cur_case = ""

  def _get_opponents( self, table, line ):
    # Can be built off of to return specific names. 
    names = []
    prefixes = [ 'Mr.', 'Mrs.', 'Ms.' ]
    for span in self.bold_spans:
      if span in line: 
        combine_if_new( names, span )
    exclude = ("z-", "staff", "district")
    names = [
      name for name in names
      if not any( ex in name.lower() for ex in exclude )
    ]
    names = [ name for name in names if len(name.split()) > 4 ]
    persons = []
    for name in names:
      parts = [ part.strip() for part in name.split(",") ]
      parts = [ part for part in parts if part ]
      parts = [ part for part in parts if not part.isdigit() ]
      parts.pop()
      if ' and ' in parts[0]:
        n_parts = [ p.strip() for p in parts[0].split(' and ') ]
        sec_first, surname = n_parts[-1].split()
        persons.append(Person( first = n_parts[0], last = surname ))
        persons.append(Person( first = sec_first,  last = surname ))
      else:
        person = Person()
        for prefix in prefixes:
          if prefix.lower() in parts[0].lower():
            person.prefix = prefix
            parts[0] = parts[0].removeprefix( prefix ).strip()
        if len( parts ) > 1:
          person.suffix = parts[1]
        person.first  = parts[0].split()[0]
        person.last   = parts[0].split()[-1]
        persons.append( person )
    if persons: 
      case = self.cur_case
      table[ case ][ "opponents" ] += len( persons )
    return table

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

  def _get_vote( self, table, text, line_no, lines ):
    if self.patterns['vote_axn'].search( text ):
      preceeding = " ".join( lines[line_no-5:line_no] )
      if not self.patterns['grant_contin'].search( preceeding ):
        vote_match = re.compile(r"(\d+)\s*[\-\u2010-\u2015]\s*(\d+)").search( text )
        if vote_match:
          yays = int( vote_match.group(1) )
          nays = int( vote_match.group(2) )
          table[ self.cur_case ]['vote'] = (
            yays, nays, yays/(yays + nays)
          )
    return table

  def _get_bold_spans( self, path ):
    with fitz.open( path ) as doc:
      for page_num, page in enumerate( doc, start = 1 ):
        for block in page.get_text("dict")["blocks"]:
          for line in block.get("lines", []):
            for span in line["spans"]:
              text = span["text"].strip()
              if not text:
                continue
              if bool( span['flags'] & 16 ) or "bold" in span['font'].lower():
                self.bold_spans.append( text )

  def scrape_minutes( self ):
    table = {}

    for fpath, text, line_no, lines in self._iter_lines( self.minutes, 3 ):
      if line_no == 0: print( f"------  {fpath}  -----" )
      found_cases = self._found_case_nos( line_no, lines )
      self.case_stack.extend( found_cases )
      table = self._add_row_if( table, found_cases )
      self._update_heading( text )
      self._update_cur_case( text )

      # Opening of the Meeting
      if not self.cur_heading:
        self.meeting_opening += text
        if not self.bold_spans:
          self._get_bold_spans( fpath )

      if "opponents" in self.fields:
        if ('oppos' in self.cur_heading.lower()) and self.cur_case:
          table = self._get_opponents( table, text )

      if ('mentions' in self.fields) and found_cases:
        table = self._incr_mentions( table, found_cases )
      if "vote" in self.fields and self.cur_case:
        table = self._get_vote( table, text, line_no, lines )

      # Last line of document
      if line_no == (len(lines)-1):

        # Housekeeping before next document.
        self.cur_heading =        ""
        self.context =            ""
        self.meeting_opening =    ""
        self.cur_case =           ""
        self.staff_speakers =     []
        self.bold_spans =         []
        self.case_stack =         []

    return table

