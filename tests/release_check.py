"""Run the local release validation sequence."""

from __future__ import annotations

import argparse
import pathlib
import shutil
import subprocess
import sys

RELEASE_STEPS = (
    "pytest",
    "build",
    "twine",
    "artifacts",
    "smoke-wheel",
    "smoke-sdist",
)


def _run(command: list[str], cwd: pathlib.Path) -> None:
    print(f"+ {' '.join(command)}")
    subprocess.run(command, cwd=cwd, check=True)


def _single_artifact(dist_dir: pathlib.Path, pattern: str) -> pathlib.Path:
    matches = sorted(dist_dir.glob(pattern))
    if len(matches) != 1:
        raise SystemExit(
            f"expected exactly one {pattern} artifact in {dist_dir}, found {len(matches)}"
        )
    return matches[0]


def _run_smoke_install(
    repo_root: pathlib.Path,
    artifact_pattern: str,
    venv_name: str,
    work_name: str,
) -> None:
    tmp_dir = repo_root / ".tmp" / "release-check"
    venv_dir = tmp_dir / venv_name
    work_dir = tmp_dir / work_name
    artifact_path = _single_artifact(repo_root / "dist", artifact_pattern)

    shutil.rmtree(venv_dir, ignore_errors=True)
    shutil.rmtree(work_dir, ignore_errors=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    _run([sys.executable, "-m", "venv", str(venv_dir)], cwd=repo_root)
    python_executable = (
        venv_dir / "Scripts" / "python.exe"
        if sys.platform == "win32"
        else venv_dir / "bin" / "python"
    )
    pip_cache = repo_root / ".tmp" / "pip-cache"
    _run(
        [
            str(python_executable),
            "-m",
            "pip",
            "install",
            "--upgrade",
            "pip",
            "--cache-dir",
            str(pip_cache),
        ],
        cwd=repo_root,
    )
    _run(
        [
            str(python_executable),
            "-m",
            "pip",
            "install",
            str(artifact_path),
            "--cache-dir",
            str(pip_cache),
        ],
        cwd=repo_root,
    )
    _run(
        [str(python_executable), str(repo_root / "tests" / "smoke_installed_package.py")],
        cwd=work_dir,
    )


def run_release_check(repo_root: pathlib.Path, skip_smoke: bool) -> None:
    _run([sys.executable, "-m", "pytest"], cwd=repo_root)
    _run([sys.executable, "-m", "build"], cwd=repo_root)
    artifacts = [str(path) for path in sorted((repo_root / "dist").glob("*"))]
    _run([sys.executable, "-m", "twine", "check", *artifacts], cwd=repo_root)
    _run([sys.executable, "tests/verify_artifacts.py", "dist"], cwd=repo_root)
    if skip_smoke:
        return
    _run_smoke_install(repo_root, "*.whl", "wheel-venv", "wheel-work")
    _run_smoke_install(repo_root, "*.tar.gz", "sdist-venv", "sdist-work")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skip-smoke",
        action="store_true",
        help="Skip wheel/sdist smoke installs.",
    )
    args = parser.parse_args()

    repo_root = pathlib.Path(__file__).resolve().parents[1]
    run_release_check(repo_root=repo_root, skip_smoke=args.skip_smoke)


if __name__ == "__main__":
    main()
