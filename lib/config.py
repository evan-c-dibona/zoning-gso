# lib/config.py

from pathlib import Path

class Config:
  project =   str( Path(__file__).resolve().parent.parent           )
  #data =      str( Path("~/data").expanduser().resolve()            )
  data=       str( Path("~/data/small-test").expanduser().resolve() )
  headings = {
    "ACKNOWLEDGEMENT OF ABSENCES":          'section',
    "APPROVAL OF MEETING MINUTES":          'section',
    "WITHDRAWALS OR CONTINUANCE":	          'section',
    "PUBLIC HEARINGS":                      'section',
    "EXPEDITED AGENDA": 	                  'section',
    "REGULAR AGENDA":                       'section',
    "ITEMS FROM THE PLANNING DEPARTMENT":   'section',
    "ITEMS FROM COMMISSIONERS":             'section',
    "ADJOURNMENT":                          'section',
    "Commission Motion":                    'motion',
    "Motion":                               'motion',
    "Motion for additional condition":      'motion',
    "Annexation":                           'motion',
    "Original Zoning":                      'motion',
    "Rezoning":                             'motion',
    "Text Amendment":                       'motion',
    "Unified Development Plan (UDP)":       'motion',
    "In Support of":                        'side',
    "In Support":                           'side',
    "In Opposition of":                     'side',
    "Opposition":                           'side',
    "Rebuttal":                             'side',
    "Recess":                               'event',
    "Summary of Amendments":                'label',
    "The text amendment":                   'label',
  }
