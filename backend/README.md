# AutoTrend AI Video Generator - Backend

FastAPI service for workflow plans and CapCut manifests. Run from the repository root:

```bash
pip install -r backend/requirements-dev.txt
uvicorn backend.main:app --reload
pytest test_core.py
```

Environment variables:
- `OPENAI_API_KEY` / `OPENAI_MODEL`: optional AI planning.
- `CORS_ORIGINS`: comma-separated allowed origins (default `http://localhost:3000`).
- `OUTPUTS_ROOT`: folder manifests are written into (default `./outputs`). The `output_dir` of `/api/runs` must be a sub-folder of it.
