"""Tests for capcut-automation core logic and API (offline paths)."""

import os
import sys
import json
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_orchestration.ai_brain import generate_workflow_plan
from automation_services.capcut_automation import build_project_manifest, automate_capcut
from automation_services.pinterest_scraper import pinterest_search_url


def test_fallback_plan_structure():
    plan = generate_workflow_plan("fitness", "fast-paced montage", 30, "energetic", "medium")
    assert plan["source"] == "rule-based"
    assert plan["title"] == "Fitness in 30 seconds"
    assert len(plan["timeline"]) == 3
    assert plan["settings"]["mood"] == "energetic"


def test_fallback_hook_scaling_with_duration():
    short = generate_workflow_plan("k", "s", 10, "m", "low")["timeline"][0]
    long = generate_workflow_plan("k", "s", 60, "m", "low")["timeline"][0]
    # hook = min(3, max(1, duration//10)) => 1 for 10s, 3 for 60s
    assert short["end"] == 1
    assert long["end"] == 3


def test_offline_plan_note_when_ai_configured_but_no_key():
    plan = generate_workflow_plan("k", "s", 10, "m", "low", use_ai=True)
    assert "note" in plan


def test_build_project_manifest_writes_file():
    with tempfile.TemporaryDirectory() as td:
        template = Path(td) / "template.json"
        template.write_text("{}", encoding="utf-8")
        asset = Path(td) / "a.jpg"
        asset.write_bytes(b"x")
        out = Path(td) / "out"
        manifest = build_project_manifest(template, [asset], out)
        assert "manifest_path" in manifest
        mp = Path(manifest["manifest_path"])
        assert mp.exists()
        data = json.loads(mp.read_text(encoding="utf-8"))
        assert data["template"] == str(template)


def test_automate_capcut_rejects_missing_files():
    try:
        automate_capcut(Path("no/such/template.json"), [Path("no/such.png")])
        assert False, "expected ValueError"
    except ValueError:
        pass


def test_pinterest_search_url_encodes_keyword():
    url = pinterest_search_url("best travel videos 2026")
    assert url.startswith("https://www.pinterest.com/search/pins/?q=")
    assert "best+travel+videos+2026" in url


def test_pinterest_search_url_rejects_empty():
    try:
        pinterest_search_url("   ")
        assert False, "expected ValueError"
    except ValueError:
        pass


# ---------- FastAPI ----------

from unittest import mock

from fastapi.testclient import TestClient
import backend.main as backend_main
from backend.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_create_workflow_offline():
    r = client.post("/api/workflows", json={"keyword": "fitness", "duration": 30})
    assert r.status_code == 201
    body = r.json()
    assert body["status"] == "planned"
    assert body["result"]["source"] == "rule-based"


def test_get_workflow_unknown_returns_404():
    assert client.get("/api/workflows/nope").status_code == 404


def test_create_run_missing_template_returns_422():
    r = client.post("/api/runs", json={"template_path": "no/such.json", "image_paths": ["nope.png"]})
    assert r.status_code == 422


def _make_inputs(td):
    template = Path(td) / "template.json"
    template.write_text("{}", encoding="utf-8")
    asset = Path(td) / "a.jpg"
    asset.write_bytes(b"x")
    return str(template), [str(asset)]


def test_create_run_writes_manifest_inside_outputs_root():
    with tempfile.TemporaryDirectory() as td:
        template, assets = _make_inputs(td)
        root = (Path(td) / "outputs").resolve()
        with mock.patch.object(backend_main, "OUTPUTS_ROOT", root):
            r = client.post("/api/runs", json={"template_path": template, "image_paths": assets, "output_dir": "job1"})
        assert r.status_code == 201
        assert Path(r.json()["result"]["manifest_path"]).parent == root / "job1"


def test_create_run_rejects_output_dir_outside_root():
    with tempfile.TemporaryDirectory() as td:
        template, assets = _make_inputs(td)
        root = (Path(td) / "outputs").resolve()
        with mock.patch.object(backend_main, "OUTPUTS_ROOT", root):
            r = client.post("/api/runs", json={"template_path": template, "image_paths": assets, "output_dir": "../escape"})
        assert r.status_code == 422
        assert not (Path(td) / "escape").exists()


def test_create_run_reports_missing_capcut_as_503():
    with tempfile.TemporaryDirectory() as td:
        template, assets = _make_inputs(td)
        root = (Path(td) / "outputs").resolve()
        with mock.patch.object(backend_main, "OUTPUTS_ROOT", root), mock.patch(
            "automation_services.capcut_automation._launch_command", return_value=None
        ):
            r = client.post("/api/runs", json={"template_path": template, "image_paths": assets, "launch_capcut": True})
        assert r.status_code == 503


def test_create_run_launches_capcut():
    with tempfile.TemporaryDirectory() as td:
        template, assets = _make_inputs(td)
        root = (Path(td) / "outputs").resolve()
        with mock.patch.object(backend_main, "OUTPUTS_ROOT", root), mock.patch(
            "automation_services.capcut_automation._launch_command", return_value=["capcut"]
        ), mock.patch("automation_services.capcut_automation.subprocess.Popen") as popen:
            r = client.post("/api/runs", json={"template_path": template, "image_paths": assets, "launch_capcut": True})
        assert r.status_code == 201
        assert r.json()["result"]["capcut"]["launched"] is True
        popen.assert_called_once_with(["capcut"])


if __name__ == "__main__":
    for name, fn in sorted(list(globals().items())):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("ALL CAPCUT TESTS PASSED")