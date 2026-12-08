import os
import glob
import calendar 

# agendas and minutes are sorted by month. 
# from the case list I need to generate an array of file names to search for reports
# for the other two I need a list of months to search

os.chdir(os.path.expanduser( '~/data/first24' ))
print( os.listdir(".") )
relevant_months = []
cases = []

document_dirs = [ 'agendas', 'minutes', 'reports' ]

with open("note") as case_nos:
    for case_no in case_nos: 
        cases.append([
            case_no.replace("-", "").strip(),
            case_no.strip()
            ])
        month = int( case_no.split('-')[2] )
        if not month in relevant_months:
            relevant_months.append( month )

print(   "Agendas present:" ) # uses first three letter abbreviation
for month in relevant_months:
    present = "❌"
    if glob.glob(f"agendas/*{calendar.month_name[month][:3]}*"):
        present = "✅"
    print( " ", calendar.month_name[month].ljust(11), 
        present, 
        len( glob.glob(f"agendas/*{calendar.month_name[month][:3]}*") )
    )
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
    if glob.glob(f"reports/{case[0]}*"): 
        present = "✅"
    print( " ", case[1], present )
