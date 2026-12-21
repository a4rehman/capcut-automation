# AutoTrend AI Video Generator - Deployment

From the repository root:

```bash
docker compose -f deployment/docker-compose.yml up --build
```

Frontend: http://localhost:3000, backend: http://localhost:8000. Opening CapCut only works when the backend runs directly on your desktop, not inside Docker.
