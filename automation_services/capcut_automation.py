"""Safe CapCut desktop integration utilities."""

from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


class CapCutLaunchError(RuntimeError):
    """Raised when CapCut cannot be launched on this machine."""


def build_project_manifest(template_path: Path, image_paths: Iterable[Path], output_dir: Path) -> dict:
    """Write a JSON manifest listing the template and assets to import into CapCut."""
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "template": str(template_path),
        "assets": [str(p) for p in image_paths],
        "next_step": "Import the listed assets into CapCut, then apply the template.",
    }
    path = output_dir / "capcut-project-manifest.json"
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    manifest["manifest_path"] = str(path.resolve())
    return manifest


def _launch_command(system: str) -> list[str] | None:
    """Return the command that opens CapCut on this OS, or None if unknown."""
    if system == "Darwin":
        return ["open", "-a", "CapCut"]
    if system == "Windows":
        override = os.getenv("CAPCUT_PATH")
        if override:
            return [override]
        local = os.getenv("LOCALAPPDATA")
        if local:
            candidate = Path(local) / "CapCut" / "Apps" / "CapCut.exe"
            if candidate.is_file():
                return [str(candidate)]
        found = shutil.which("CapCut")
        return [found] if found else None
    override = os.getenv("CAPCUT_PATH") or shutil.which("capcut")
    return [override] if override else None


def automate_capcut(template_path: Path, image_paths: Iterable[Path]) -> dict:
    """Validate the inputs and open CapCut so the user can import the assets.

    CapCut has no public automation API, so importing and applying the template
    is still a manual step. Returns a status dict on success and raises
    ValueError for bad inputs or CapCutLaunchError if CapCut cannot be opened.
    """
    image_paths = list(image_paths)
    if not template_path.is_file() or any(not path.is_file() for path in image_paths):
        raise ValueError("All template and asset paths must point to existing files.")

    command = _launch_command(platform.system())
    if command is None:
        raise CapCutLaunchError(
            "Could not find CapCut on this machine. Set CAPCUT_PATH to the CapCut executable."
        )
    try:
        subprocess.Popen(command)  # noqa: S603 - fixed command, no shell
    except OSError as exc:
        raise CapCutLaunchError(f"Could not open CapCut: {exc}") from exc
    return {
        "launched": True,
        "note": "CapCut was opened. Import the assets listed in the manifest and apply the template.",
    }
