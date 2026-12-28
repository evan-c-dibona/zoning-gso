# A Paralegal Adventure Into Causality

**Question:** To what extent, in Greensboro, does the opposition of local residents affect the recommendations of the city's Zoning Commission?

## Data
- Beginning with 24 Zoning Commission cases from 2026: agendas, minutes, and staff reports. 

## Working DAG

    [Opposition]

./plat extract   →  raw.json
./plat clean     →  cases.csv
./plat model     →  results.json   (reads dag + cases.csv)
./plat test      →  checks on the results


* See my [LinkedIn](https://www.linkedin.com/in/evan-dibona-ab9797447/) for the posts about this project. 

