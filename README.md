# Hevy Muscle Progress — local website

A standalone version of your muscle-wise dashboard. No Hevy Pro, API key, Node.js, dependencies, or internet connection required.

## Run it

Install Python 3 if you do not have it. Extract the ZIP and open a terminal in the Hevy_Muscle_Progress directory.

```sh
python app.py
```

On systems where Python is named python3, run:

```sh
python3 app.py
```

Open http://127.0.0.1:8000 in a browser on the same computer. Leave the terminal running while using the dashboard. Press Ctrl+C to stop the server. The server listens only on the local computer.

## Update the data each month

1. In Hevy, open Profile > Settings > Export & Import Data > Export Data > Export Workouts.
2. Save the CSV directly in the workouts/ folder. You can retain older exports, give each a unique name, or overwrite the preceding file.
3. Visit the dashboard and the server reads the folder automatically. It refreshes every 60 seconds while the page is visible, when returning to the tab, or when you click Refresh folder.

The original export is included separately as workouts/workout_data.csv so the dashboard is ready to run. No personal data is embedded in index.html.

- Newest complete export (default): uses the CSV containing the latest logged workout, with modification time breaking ties. Choose this to respect edits or deletions in complete Hevy exports.
- Combine monthly files (deduplicate): merges sets by workout start time, exercise name, and set index; newer records override overlaps. Choose this for separate monthly batches, not to reflect historical deletions.

If you prefer a different folder or port:

```sh
python app.py --folder "/path/to/Hevy Workouts" --port 8080
```

Then open http://127.0.0.1:8080.

## Project files

- index.html: complete responsive HTML, CSS, and JavaScript dashboard.
- app.py: small Python standard-library HTTP server; reads CSV files in the selected folder, without external network services or dependencies.
- workouts/: your CSV files (directly inside the folder, not in subfolders).
- README.md: instructions.

You can also open index.html directly as a standalone page, but automatic server-folder updates require app.py. Browser folder selection or CSV import remains available as a fallback. This local server is intentionally not configured for access from other devices. Exported workout logs contain personal information; remove the workouts directory before sharing the project.

## Analytics

The dashboard shows front/back muscle maps, primary and secondary set counts, exercise progress, weekly sets, date filters, training volume, and training frequency. Progress is a comparable logged-exercise performance estimate, not measured muscle growth. The rep-adjusted mode uses Epley estimates for sets of 1–15 reps and compares early/recent median best session performances; scores require four qualifying sessions. Muscle scores are the median of eligible primary exercises. The heaviest-load alternative is also available.

All workouts remain on your computer. No uploads to an external service are made by this local app.
