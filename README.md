# AutoTrend – CapCut workflow planner

Turns a topic into a short-video edit plan and prepares a CapCut project manifest.

## Run it locally

You need **Python 3.10+** and **Node.js 20+**.

- **Windows:** double-click `start.bat`
- **macOS / Linux:** run `./start.sh`

The first run installs everything (a few minutes). Then open http://localhost:3000.
The API runs on http://localhost:8000 (docs at http://localhost:8000/docs).

Optional settings (set these as environment variables before starting):
- `OPENAI_API_KEY` – enables AI-enhanced plans.
- `CAPCUT_PATH` – path to CapCut if it is installed somewhere non-standard.

## Run the tests

```bash
pip install -r backend/requirements-dev.txt
pytest test_core.py
```

See the README in each folder for details.
