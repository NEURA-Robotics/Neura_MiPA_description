"""Assert every mesh and USD file in the working tree is a Git LFS object.

Scans the repo for .stl/.glb/.obj/.usd on disk (not only already-tracked LFS
paths). Each path must appear in the git index as an LFS pointer blob.
Working-tree content after `git lfs pull` is checked in test_urdf.py.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MESH_SUFFIXES = {".stl", ".glb", ".obj", ".usd"}
LFS_POINTER_PREFIX = b"version https://git-lfs.github.com/spec/v1\n"


def mesh_files_on_disk() -> list[str]:
    """Return repo-relative paths of every mesh file under the working tree."""
    paths: list[str] = []
    for path in REPO.rglob("*"):
        if not path.is_file():
            continue
        if ".git" in path.parts:
            continue
        if path.suffix.lower() not in MESH_SUFFIXES:
            continue
        paths.append(str(path.relative_to(REPO)))
    return sorted(paths)


def index_blob_is_lfs_pointer(repo_path: str) -> bool:
    """True when the index (or HEAD) stores repo_path as an LFS pointer."""
    for spec in (f":{repo_path}", f"HEAD:{repo_path}"):
        result = subprocess.run(
            ["git", "-C", str(REPO), "cat-file", "-p", spec],
            capture_output=True,
            check=False,
        )
        if result.returncode == 0:
            return result.stdout.startswith(LFS_POINTER_PREFIX)
    return False


def test_mesh_files_are_git_lfs_objects() -> None:
    paths = mesh_files_on_disk()
    assert paths, "expected .stl/.glb/.obj files in the working tree"

    not_lfs = [path for path in paths if not index_blob_is_lfs_pointer(path)]
    assert not not_lfs, (
        "these mesh files are missing from Git LFS (untracked or regular git "
        "blobs); add them with Git LFS (see .gitattributes) or remove them: "
        + ", ".join(not_lfs)
    )
