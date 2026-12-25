# Muscle Progress 2 – upgrade for Hevy workout analytics

This is a drop-in source upgrade for the earlier Hevy dashboard. It retains the original muscle map, date filters, workout folder, full-history/merge workflow and Render authentication. It does not require new Python dependencies or Hevy Pro.

## Upgrade your existing repository without losing data

1. Make a backup or new Git branch.
2. Replace **index.html**, **app.py** and **requirements.txt** with the files in this package. Add **analytics.js** and **test_analytics.js** at the same repository root. Replace or merge README.md.
3. Keep your existing `workouts/` directory and CSV exports unchanged. This upgrade ZIP deliberately contains no personal CSV data.
4. Commit and push the code to GitHub, then redeploy your Render service. Your existing `hevy-muscle-local-v1` browser settings key is retained; old primary-only mappings remain supported. Keep a backup of the original export(s).
5. Open the dashboard and check the latest import status. New bodyweight/mapping preferences are stored per browser. Make a settings backup from the dashboard if you move devices.

### Render

- Build command: `pip install -r requirements.txt`
- Start command: `python app.py`
- Health check path: `/health`
- Environment: set `DASHBOARD_PASSWORD` to a strong secret and optionally `DASHBOARD_USERNAME` (default `admin`). The service uses Render's `PORT` and binds to `0.0.0.0`. Local hosting binds to loopback.
- The server authenticates the HTML, JS, and CSV endpoint on Render. The health check reveals only OK. Keep the source repository private if it contains personal workout exports. Render reads its own server-side folder, not the computer or phone's path.

### Local

```sh
python app.py
```

Open http://127.0.0.1:8000. For a custom location: `python app.py --folder "/path/to/Hevy Workouts" --port 8080`. Save your next Hevy exports directly in the selected server or browser folder. The website refreshes while visible every minute or on demand.

## What's new

- **Weighted volume:** direct sets + secondary sets × a configurable fraction (default 0.5, with 0/0.25/0.75/1 alternatives). Direct and indirect counts remain visible. The front/back muscle map can show weighted sets or 28-day performance change.
- **Recent strength:** median best qualifying session e1RM (or heaviest positive load) during the most recent 28 days vs the preceding 28. Require two qualifying sessions in each window. Keep the previous first/last medians for the date-range filter. Aggregate only primary exercises and show no score when data is insufficient.
- **Exercise detail:** total reps, average positive working load, set count, session count, latest rolling comparison, highest e1RM, heaviest set and rep records by load across all imported history.
- **Workload and consistency:** weekly chart, latest/prior 7-day weighted volume, 28-day average per week, distinct training days, days since last direct or secondary involvement (relative to latest logged workout), longest recorded training-day streak, copyable summary. Workload bands are descriptive, not prescriptions. Training logs alone cannot detect true overtraining or recovery.
- **Bodyweight:** optional manual dated kg measurements or a CSV with `date,weight_kg`. Dates should be ISO YYYY-MM-DD. Shows 7-day mean, change since an observation at least 28 days earlier, relative e1RM and an indexed chart for the selected exercise. A bodyweight reading is matched to the same day or nearest prior reading (maximum 7 days). No bodyweight is invented. Measurements are stored in the current browser; export for backup. Do not put bodyweight files in the workout export folder; import them separately.
- **Mapping editor:** primary muscle and secondary muscles editable. An explicit alias can combine genuinely comparable exercise names (not barbell/dumbbell or different equipment by default). Merging CSVs still uses the raw exercise name, date and set index, before aliases.
- **Validation:** CSV schema and numeric/date checks, exact duplicate removal, conflicting duplicate rejection, filename and error details for skipped files. Invalid files do not crash the dashboard; if none are valid the last loaded history is preserved. Use newest complete export mode to reflect deletions.
- **Backup:** export/import dashboard mapping settings, fractional weight and bodyweight measurements as JSON; raw workout files are still managed separately.
- **Modular analytics:** pure calculation functions in `analytics.js`, UI and SVG charts in `index.html`, HTTP server only in `app.py`. No framework or database migration.

## Test

Python 3 is enough to run the application. If Node.js 18+ is installed, run:

```sh
node --test test_analytics.js
```

The suite checks working-set rules, Epley formula, fractional volume, early/recent and rolling comparisons, workload boundaries, validation, merge deduplication, bodyweight matching, and optionally your existing export.

## Interpretation

Training volume uses logged reps and load. Negative assistance and bodyweight-only sets can contribute to set counts but are not positive-load e1RM observations. Weighted sets are an approximate accounting method, not measured hypertrophy. Estimated strength and relative strength cannot establish muscle mass gained or retained. Comparisons depend on similar exercise setup, logging, effort and range of motion. Partial windows without sufficient history are shown as missing rather than extrapolated. Training reports are based on the most recent logged workout, not today's date when your data is stale.
