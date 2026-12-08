import sys
import fitz
import os
import glob
import calendar 

os.chdir(os.path.expanduser( '~/data/first24' ))

doc = fitz.open( "reports/Z2602003 3706 Richfield Road.pdf" )

first_page = doc[0]

print( first_page.get_text() )

for block in first_page.get_text("blocks"):
    x0, y0, x1, y1, text, *_ = block
    print( round(y0), round(x0), repr(text))
