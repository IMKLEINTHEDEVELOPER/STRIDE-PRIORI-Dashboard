# STRIDE PRIORI Dashboard

Interactive dashboard of Philippine public schools showing FY 2027 PRIORI infrastructure priority tiers. It is part of STRIDE (Strategic Resource Inventory for Deployment Efficiency) and covers 48,825 schools.

**Live site:** <https://imkleinthedeveloper.github.io/STRIDE-PRIORI-Dashboard/>

## Features

- **Resource Map**: every school with valid coordinates, colored by priority tier, with light, street, satellite and dark basemaps.
- **School profiles**: location, enrolment by grade level, class size and shifting, building condition, utilities, hazards, and PRIORI scores by program.
- **PRIORI overview**: priority tiers by region and the primary recommended package.
- **Masterlist of Projects**: schools with programmed classroom projects for FY 2023–2026, downloadable as CSV.
- **Search and filters**: search by school ID, school name or municipality, and filter by region, division, school level or, in the masterlist, fiscal year.

The Human Resource Information module is a placeholder; no HR data is included yet.

## Run locally

There is nothing to install or build beyond Python 3. From the repository root:

```sh
python -m http.server 8766 --bind 127.0.0.1 --directory priori-dashboard
```

Then open <http://127.0.0.1:8766>. An internet connection is needed for Leaflet, the fonts, the logos and the map tiles.

## Project structure

```text
priori-dashboard/
├── index.html            # The whole app: markup, styles and scripts
├── data/
│   ├── schools.js        # Summary row for every school, plus lookup lists
│   └── detail/           # School profiles, split into files loaded on demand
└── tools/
    └── build_data.py     # Generates the data files from the source CSVs
```

## Update the data

The source CSVs are not in this repository. With both files available, run:

```sh
python priori-dashboard/tools/build_data.py 4_Master_PRIORI_PlugIn.csv 2_GradeLevel_Enrolment_Classes.csv priori-dashboard/data
```

The script reads columns by position, so the CSV column order must stay the same.

## Data notes

- Schools without valid coordinates are searchable and listed, but not plotted on the map.
- Records whose PRIORI score could not be computed in the source workbook are shown as **Under validation**.
- Indicators are as submitted by schools and validated by EFD. Figures may change as validation continues.
