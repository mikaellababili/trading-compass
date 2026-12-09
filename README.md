# Trading Compass

A personal recruiting tracker for breaking into trading: applications by firm type, people ranked by how much they can help, and a suggested next step for each. See `SPEC.md`.

## Run it
Double-click `Open Trading Compass.command` (or run `python3 -I tools/serve.py`) and open http://localhost:8000/index.html.

`index.html` is the daily terminal view (Today, People, Firms, Pipeline, Events). `full.html` is the original full app with every tab and form.

## Data and backups
Data lives in the browser (localStorage). The local server saves backups to `~/ai-workshop/backups/trading-compass/`. Personal data files are git-ignored and backed up to Google Drive instead.
