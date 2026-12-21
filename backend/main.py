from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from ai_orchestration.ai_brain import generate_workflow_plan
from automation_services.capcut_automation import (
    CapCutLaunchError,
    automate_capcut,
    build_project_manifest,
)

# Manifests are only ever written inside this folder.
OUTPUTS_ROOT = Path(os.getenv("OUTPUTS_ROOT", "./outputs")).expanduser().resolve()


class WorkflowRequest(BaseModel):
    keyword: str = Field(min_length=2, max_length=120)
    video_style: str = Field(default="fast-paced montage", max_length=80)
    duration: int = Field(default=30, ge=5, le=180)
    mood: str = Field(default="energetic", max_length=80)
    transition_intensity: Literal["low", "medium", "high"] = "medium"
    use_ai: bool = False


class RunRequest(BaseModel):
    template_path: str
    image_paths: list[str] = Field(min_length=1, max_length=50)
    # Sub-folder of OUTPUTS_ROOT to write the manifest into.
    output_dir: str = Field(default="", max_length=200)
    launch_capcut: bool = False


class Job(BaseModel):
    id: str
    status: Literal["planned", "completed", "failed"]
    created_at: datetime
    result: dict


app = FastAPI(title="AutoTrend Video Workflow API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",") if o],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
jobs: dict[str, Job] = {}


def resolve_output_dir(name: str) -> Path:
    """Resolve a requested output folder, refusing anything outside OUTPUTS_ROOT."""
    target = (OUTPUTS_ROOT / name).resolve()
    if not target.is_relative_to(OUTPUTS_ROOT):
        raise ValueError(f"output_dir must stay inside {OUTPUTS_ROOT}")
    return target


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "time": datetime.now(timezone.utc).isoformat()}


@app.post("/api/workflows", response_model=Job, status_code=201)
def create_workflow(request: WorkflowRequest) -> Job:
    plan = generate_workflow_plan(**request.model_dump())
    job = Job(id=str(uuid4()), status="planned", created_at=datetime.now(timezone.utc), result=plan)
    jobs[job.id] = job
    return job


@app.get("/api/workflows/{job_id}", response_model=Job)
def get_workflow(job_id: str) -> Job:
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return jobs[job_id]


@app.post("/api/runs", response_model=Job, status_code=201)
def create_run(request: RunRequest) -> Job:
    try:
        template = Path(request.template_path).expanduser().resolve()
        assets = [Path(item).expanduser().resolve() for item in request.image_paths]
        if not template.is_file():
            raise ValueError(f"Template not found: {template}")
        missing = [str(item) for item in assets if not item.is_file()]
        if missing:
            raise ValueError(f"Asset files not found: {', '.join(missing)}")
        manifest = build_project_manifest(template, assets, resolve_output_dir(request.output_dir))
        if request.launch_capcut:
            manifest["capcut"] = automate_capcut(template, assets)
    except (ValueError, OSError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except CapCutLaunchError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    job = Job(id=str(uuid4()), status="completed", created_at=datetime.now(timezone.utc), result=manifest)
    jobs[job.id] = job
    return job
