import sys
import fitz

doc = fitz.open( "agendas/Agenda Package - PZC_Aug17_2026.pdf" )
print( doc )
for i, page in enumerate( doc ):
    print( "======= " + str( i ) + " ======" )
    print( page.get_text() )
