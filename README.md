# Predicting Falcon 9 first-stage landings

Satish Kumar | IBM Applied Data Science Capstone

[Read the report](Data_Science_Capstone_Project_Report.pdf) · [View analysis](SpaceX_Analysis.ipynb) · [Explore the map notebook](Launch_Map.ipynb)

## Findings

Of 90 flights, 60 met the course definition of a successful landing. A sigmoid SVM achieved 84.8% mean validation accuracy. All four classifiers correctly predicted 15 of 18 test outcomes. The SVM recovered every positive case but predicted three unconfirmed landings as successes.

## Run locally

Use Python 3.12 in a virtual environment. Run these commands from the project directory.

```bash
python -m pip install -r requirements.txt
python analysis.py
python charts.py
python map_sites.py
python dashboard.py
```

Open http://127.0.0.1:8050 in a browser for Dash. Open launch_map.html locally with internet access for Leaflet and OpenStreetMap tiles. Enable the flight cluster layer and click clusters to expand them. GitHub preview may suppress interactive content. In VS Code or Jupyter, select the same Python environment and run each notebook from top to bottom.

## Data and scope

- [IBM Skills Network data directory](https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/) supplies API_call_spacex_api.json, dataset_part_1.csv, dataset_part_2.csv, spacex_launch_geo.csv and spacex_launch_dash.csv. The script contains the direct download paths. The saved response comes from the [SpaceX API](https://github.com/r-spacex/SpaceX-API). Matching dates connect the filtered launches to IBM's enriched records. The prepared data already include mean-filled payloads.
- The 90-flight model includes five successful ocean outcomes. The 56-flight SQL, map and Dash sample uses its own labels and separates the two Cape Canaveral names. SQL aggregates here apply to this smaller sample, so they can differ from results in the separate IBM SQL lab.
- [Wikipedia contributors, List of Falcon 9 and Falcon Heavy launches](https://en.wikipedia.org/w/index.php?title=List_of_Falcon_9_and_Falcon_Heavy_launches&oldid=1027686922), revision 1027686922. The adapted table extract wiki_rows.csv retains numbered ten-field rows and removes citations. Attribution and share-alike terms for that extract follow [CC BY-SA](https://creativecommons.org/licenses/by-sa/4.0/). Delete wiki_rows.csv to fetch and parse the historical revision again.
- [Folium example boundaries](https://github.com/python-visualization/folium/blob/main/examples/data/us-states.json) supply states.json. Map tiles © OpenStreetMap contributors. The coastal reference is an approximate selected point.

## Validation

The analysis uses an 80/20 split with seed 2, a training-only scaling pipeline and ten-fold grid search. See scores.json for validation accuracy, test accuracy and the confusion matrix in class order 0, 1. Future work should split by date and booster serial and audit feature availability at launch time.
