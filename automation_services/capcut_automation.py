"""Safe CapCut desktop integration utilities."""
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Iterable
def build_project_manifest(template_path: Path, image_paths: Iterable[Path], output_dir: Path) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = {"created_at":datetime.now(timezone.utc).isoformat(),"template":str(template_path),"assets":[str(p) for p in image_paths],"next_step":"Import the listed assets into CapCut, then apply the template."}
    path = output_dir / "capcut-project-manifest.json"
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    manifest["manifest_path"] = str(path.resolve())
    return manifest
def automate_capcut(template_path: Path, image_paths: Iterable[Path]) -> None:
    try: import pyautogui
    except ImportError as exc: raise RuntimeError("Install pyautogui to enable desktop automation.") from exc
    if not template_path.is_file() or any(not path.is_file() for path in image_paths): raise ValueError("All template and asset paths must point to existing files.")
    pyautogui.PAUSE = 0.5
    pyautogui.hotkey("win", "r"); pyautogui.write("capcut"); pyautogui.press("enter")
    raise RuntimeError("CapCut was opened. Complete import manually or configure a version-specific adapter.")
