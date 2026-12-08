import os
import glob
import calendar 
import json

# This file needs to be entirely restructured when this project uses different 
# data. I need each case number to have a list of documents which reference it.

# agendas and minutes are sorted by month. 
# from the case list I need to generate an array of file names to search for reports
# for the other two I need a list of months to search

os.chdir(os.path.expanduser( '~/data/first24' ))
relevant_months = []
cases = []

with open("note") as case_nos:
    for case_no in case_nos: 
        cases.append([
            case_no.strip(),                    # hyphenated No.
            case_no.replace("-", "").strip(),   # Flat No.
            { 
             'agendas': [],
             'minutes': [],
             'reports': []
            }
            ])
        month = int( case_no.split('-')[2] )
        if not month in relevant_months:
            relevant_months.append( month )

print(   "Agendas present:" ) # uses first three letter abbreviation
for month in relevant_months:
    present = "❌"
    agenda_file = glob.glob(f"agendas/*{calendar.month_name[month][:3]}*")[0]
    if agenda_file:
        present = "✅"
    print( " ", calendar.month_name[month].ljust(11), 
        present, 
        len( glob.glob(f"agendas/*{calendar.month_name[month][:3]}*") )
    )
    for case in cases:
        if agenda_file and ( int( case[0].split("-")[2] ) == month ):
            case[2]['agendas'].append( agenda_file )

print( "\nMinutes present:" )

for month in relevant_months:
    present = "❌"
    for fname in os.listdir( "minutes" ):
        dstart = fname.index( "for " ) + 4
        fmonth = int( fname[dstart:(dstart + 2)] )
        if fmonth > 12:
            dstart = dstart + 4
            fmonth = int( fname[dstart:(dstart + 2)] )
        if month == fmonth: 
            present = "✅"
    print( " ", calendar.month_name[month].ljust(11), 
          present, 
    )

print( "\nReports present:" )
for case in cases:
    present = "❌"
    case_fname = glob.glob(f"reports/{case[1]}*")
    case[2]['reports'].append( case_fname )
    if case_fname: 
        present = "✅"
    print( " ", case[0], present )

with open("out.json", 'w') as cases_json:
    json.dump( cases, cases_json, indent=2 )
