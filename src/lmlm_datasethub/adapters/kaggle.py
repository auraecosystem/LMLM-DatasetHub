"""Kaggle CLI adapter; authentication remains in Kaggle's local config."""
import subprocess
from pathlib import Path

def download_kaggle_model(model_handle: str, destination: str | Path) -> Path:
    target = Path(destination)
    target.mkdir(parents=True, exist_ok=True)
    try:
        subprocess.run(["kaggle", "models", "instances", "versions", "download",
                        model_handle, "-p", str(target)], check=True)
    except FileNotFoundError as exc:
        raise RuntimeError("Kaggle CLI is not installed or not on PATH.") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"Kaggle download failed (exit {exc.returncode}).") from exc
    return target
