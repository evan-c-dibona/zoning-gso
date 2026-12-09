import os
import glob
import calendar 
import json

# Go through each folder -- agendas, minutes, and reports -- running an inventory and building a manifest.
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
present = "❌"
present = "✅"

## Export the manifest.

print( json.dumps( cases, indent = 2 ) )
