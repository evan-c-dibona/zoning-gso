# A Paralegal Adventure Into Causality


**Question:** To what extent, in Greensboro, does the opposition of local residents affect the recommendations of the city's Zoning Commission?

* See my [LinkedIn](https://www.linkedin.com/in/evan-dibona-ab9797447/) for the posts about this project. 

## Data
- Beginning with 24 Zoning Commission cases from 2026: agendas, minutes, and staff reports. 

## Working DAG

    [Opposition]

./plat extract   →  raw.json
./plat clean     →  cases.csv
./plat model     →  results.json   (reads dag + cases.csv)
./plat test      →  checks on the results


## Revision Principles
- regularly iterate and rewrite from the top down and from the bottom up. 
- Keep code as lean and expressive and as beautiful as possible. 
- The goal of this revision is to nudge it in the direction of my personal causal framework. 
- A tool and can return to again and again in unique causal problems.
