"""Integrity tests for the MiPA URDF/xacro descriptions.

Run from the repo root: pytest tests
"""
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent

# (directory, xacro file, xacro args, committed URDF); keep in sync with
# scripts/generate_urdfs.sh.
VARIANTS = [
    ("mipa-3_8", "mipa-3_8.urdf.xacro", [], "mipa-3_8.urdf"),
    ("mipa-3_8", "mipa-3_8.urdf.xacro", ["use_gemini_extrinsics:=true"], "mipa-3_8_extrinsics.urdf"),
    ("mipa-3_8_left_arm", "mipa_3_8_left_arm.urdf.xacro", [], "mipa_3_8_left_arm.urdf"),
    ("mipa-3_8_right_arm", "mipa_3_8_right_arm.urdf.xacro", [], "mipa_3_8_right_arm.urdf"),
]
URDFS = [REPO / d / urdf for d, _, _, urdf in VARIANTS]


def urdf_id(path):
    return path.name


def load(path):
    return ET.parse(path).getroot()


def test_all_urdfs_are_covered():
    assert set(REPO.glob("*/*.urdf")) == set(URDFS)


@pytest.mark.parametrize("directory, xacro_file, args, urdf", VARIANTS, ids=[v[3] for v in VARIANTS])
def test_urdf_is_up_to_date(directory, xacro_file, args, urdf):
    generated = subprocess.run(
        ["xacro", xacro_file, *args],
        cwd=REPO / directory, capture_output=True, text=True, check=True,
    ).stdout
    committed = (REPO / directory / urdf).read_text()
    assert generated == committed, "Run ./scripts/generate_urdfs.sh and commit the result."


@pytest.mark.parametrize("urdf", URDFS, ids=urdf_id)
def test_urdf_is_syntactically_valid(urdf):
    if shutil.which("check_urdf") is None:
        pytest.skip("check_urdf not installed (apt install liburdfdom-tools)")
    result = subprocess.run(["check_urdf", str(urdf)], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("urdf", URDFS, ids=urdf_id)
def test_all_referenced_meshes_exist(urdf):
    missing = [
        mesh.get("filename") for mesh in load(urdf).iter("mesh")
        if not (urdf.parent / mesh.get("filename")).is_file()
    ]
    assert not missing


@pytest.mark.parametrize("urdf", URDFS, ids=urdf_id)
def test_inertias_are_physically_plausible(urdf):
    for link in load(urdf).findall("link"):
        inertial = link.find("inertial")
        if inertial is None:
            continue
        mass = float(inertial.find("mass").get("value"))
        inertia = inertial.find("inertia")
        ixx, iyy, izz = (float(inertia.get(k)) for k in ("ixx", "iyy", "izz"))
        name = link.get("name")
        assert mass > 0, name
        assert min(ixx, iyy, izz) > 0, name
        assert ixx + iyy >= izz and ixx + izz >= iyy and iyy + izz >= ixx, name


@pytest.mark.parametrize("urdf", URDFS, ids=urdf_id)
def test_joint_limits_are_plausible(urdf):
    for joint in load(urdf).findall("joint"):
        if joint.get("type") in ("revolute", "prismatic"):
            limit = joint.find("limit")
            assert limit is not None, joint.get("name")
            assert float(limit.get("lower")) < float(limit.get("upper")), joint.get("name")


def canonical(element, base):
    """Comparable form of an element; mesh paths resolved relative to base."""
    attrs = dict(element.attrib)
    if element.tag == "mesh":
        attrs["filename"] = (base / attrs["filename"]).resolve()
    return (element.tag, sorted(attrs.items()), [canonical(c, base) for c in element])


@pytest.mark.parametrize("arm", ["mipa-3_8_left_arm/mipa_3_8_left_arm.urdf",
                                 "mipa-3_8_right_arm/mipa_3_8_right_arm.urdf"])
def test_arm_matches_full_robot(arm):
    arm_urdf = REPO / arm
    full_urdf = REPO / "mipa-3_8/mipa-3_8.urdf"
    full = {(e.tag, e.get("name")): e for e in load(full_urdf)}

    for element in load(arm_urdf):
        if element.tag not in ("link", "joint") or element.get("name") == "world":
            continue
        key = (element.tag, element.get("name"))
        assert key in full, f"{key} missing in full robot"
        counterpart = full[key]
        # The arm's root joint hangs off "world" standalone, off the torso in the full robot.
        if element.find("parent") is not None and element.find("parent").get("link") == "world":
            element.remove(element.find("parent"))
            counterpart.remove(counterpart.find("parent"))
        assert canonical(element, arm_urdf.parent) == canonical(counterpart, full_urdf.parent), key
