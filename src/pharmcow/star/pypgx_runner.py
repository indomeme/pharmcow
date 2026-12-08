from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

from pharmcow.errors import PharmcowError
from pharmcow.settings import settings


def run_pypgx(
    gene: str,
    vcf_path: Path,
    output_dir: Path,
    *,
    assembly: str = "GRCh38",
    timeout: int = 600,
) -> Path:
    """Run the public pypgx chip pipeline for one gene and return results.zip."""
    output = Path(output_dir)
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        shutil.rmtree(output)

    env = os.environ.copy()
    threads = str(settings.pypgx_threads)
    env.setdefault("OMP_NUM_THREADS", threads)
    env.setdefault("OPENBLAS_NUM_THREADS", threads)
    env.setdefault("MKL_NUM_THREADS", threads)

    command = [
        sys.executable,
        "-m",
        "pypgx",
        "run-chip-pipeline",
        gene,
        str(output),
        str(vcf_path),
        "--assembly",
        assembly,
        "--force",
    ]
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise PharmcowError(
            "TOOL_FAILED",
            f"pypgx timed out after {timeout}s for {gene}.",
        ) from exc

    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout or "").strip()[-1000:]
        raise PharmcowError(
            "TOOL_FAILED",
            f"pypgx failed for {gene}: {detail}",
        )

    results = output / "results.zip"
    if not results.exists():
        raise PharmcowError("TOOL_FAILED", f"pypgx produced no results.zip for {gene}.")
    return results
