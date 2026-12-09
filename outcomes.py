import json
import os
import fitz
import re

cases = {}
with open( "manifest.json", "r") as json_f:
    cases = json.load( json_f )

os.chdir(os.path.expanduser( '~/data/first24' ))

ix = 0

for case in cases.values():
    minutes = fitz.open( case['minutes'][0] )
    mtext = ""
    for mpage in minutes:
        mtext += mpage.get_text("text") 
    minutes.close()

    mstart = mtext.find(case['dashed'] + ':')
    mtext = mtext[mstart:]

    vote_match = re.search( r"voted\s+(\d+)\s*(?:—|–|-)\s*(\d+)", mtext )
    if vote_match:
        vote = vote_match.groups()
        print( ix, '\t', case['dashed'], vote )
    else:
        print( ix, '\t', case['dashed'], "no match")
    ix += 1

