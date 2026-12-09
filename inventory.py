import os
import glob
import calendar 
import json

# Go through each folder -- agendas, minutes, and reports -- running an inventory and building a manifest.
cwd = os.getcwd()
os.chdir(os.path.expanduser( '~/data/first24' ))

cases = {}

# Read case numbers from file and assemble the manifest's structure. 
with open("cases") as case_nos:
    for case_no in case_nos: 
        case = case_no.strip()
        cases[case.replace('-', '')] = {
                'year':     2000 + int( case.split('-')[1] ),
                'month':           int( case.split('-')[2] ),
                'case':            int( case.split('-')[3] ), 
                'dashed': case,
                'agendas': [], 
                'minutes': [], 
                'reports': [], 
        }

#### AGENDAS
for case in cases:
    month = calendar.month_name[ cases[case]['month'] ][:3] 
    year =  str( cases[case]['year'] )
    id_str = "*" + month + "*_" + year + '*'

    cases[case]['agendas'] = glob.glob( "agendas/" + id_str )

#### MINUTES
for case in cases:
    month = str( cases[case]['month'] ).zfill(2)
    year =  str( cases[case]['year'] )
    id_str = "*for " + month + "*"

    cases[case]['minutes'] = glob.glob( "minutes/" + id_str + "*" + year[2:4] + "*" )
    if len( cases[case]['minutes'] ) == 0: 
        cases[case]['minutes'] = glob.glob( f"minutes/*{year + month}*" )

#### REPORTS
for case in cases:
    fnames = glob.glob(f"reports/{case}*")
    cases[case]['reports'] = fnames

## Accounting for documents. Multi-column.
def present( ary ):
    els = len( ary )
    if   els == 0:
        return '❌'
    elif els == 1:
        return '✅'
    elif els  > 1:
        return els

for case in cases: 
    print( "\t", cases[case]['dashed'], 
          present( cases[case]['agendas'] ), 
          present( cases[case]['minutes'] ), 
          present( cases[case]['reports'] ) )

## Export the manifest.

os.chdir( cwd )
with open( "manifest.json", "w") as m:
    json.dump( cases, m, indent = 2 )

print( "Manifest saved at: " + cwd + "/manifest.json" )
