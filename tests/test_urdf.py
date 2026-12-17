"""Integrity tests for the MiPA URDF/xacro descriptions.

Run from the repo root: pytest tests
"""
import shutil
import struct
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

Canonical = tuple[str, list[tuple[str, str]], list["Canonical"]]

REPO = Path(__file__).resolve().parent.parent
PACKAGE = "neura_mipa_description"
PACKAGE_URI = f"package://{PACKAGE}/"

# (directory, xacro file, xacro args, committed URDF); keep in sync with
# scripts/generate_urdfs.sh.
VARIANTS: list[tuple[str, str, list[str], str]] = [
    ("robots/mipa-3_8", "mipa-3_8.urdf.xacro", [], "mipa-3_8_sim.urdf"),
    ("robots/mipa-3_8_left_arm", "mipa_3_8_left_arm.urdf.xacro", [], "mipa_3_8_left_arm.urdf"),
    ("robots/mipa-3_8_right_arm", "mipa_3_8_right_arm.urdf.xacro", [], "mipa_3_8_right_arm.urdf"),
]
URDFS = [REPO / d / urdf for d, _, _, urdf in VARIANTS]


def urdf_id(path: Path) -> str:
    return path.name


def load(path: Path) -> ET.Element:
    return ET.parse(path).getroot()


def child(element: ET.Element, tag: str) -> ET.Element:
    found = element.find(tag)
    assert found is not None, f"<{element.tag} name={element.get('name')!r}> has no <{tag}>"
    return found


def attr(element: ET.Element, name: str) -> str:
    value = element.get(name)
    assert value is not None, f"<{element.tag}> has no {name!r} attribute"
    return value


def resolve_mesh(filename: str, base: Path) -> Path:
    """Resolve a mesh filename against the package share or a URDF directory."""
    if filename.startswith(PACKAGE_URI):
        return (REPO / filename[len(PACKAGE_URI):]).resolve()
    return (base / filename).resolve()


def test_all_urdfs_are_covered() -> None:
    assert set(REPO.glob("robots/*/*.urdf")) == set(URDFS)


@pytest.mark.parametrize("directory, xacro_file, args, urdf", VARIANTS, ids=[v[3] for v in VARIANTS])
def test_urdf_is_up_to_date(directory: str, xacro_file: str, args: list[str], urdf: str) -> None:
    generated = subprocess.run(
        ["xacro", xacro_file, *args],
        cwd=REPO / directory, capture_output=True, text=True, check=True,
    ).stdout
    committed = (REPO / directory / urdf).read_text()
    assert generated == committed, "Run ./scripts/generate_urdfs.sh and commit the result."


@pytest.mark.parametrize("urdf", URDFS, ids=urdf_id)
def test_urdf_is_syntactically_valid(urdf: Path) -> None:
    if shutil.which("check_urdf") is None:
        pytest.skip("check_urdf not installed (apt install liburdfdom-tools)")
    result = subprocess.run(["check_urdf", str(urdf)], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("urdf", URDFS, ids=urdf_id)
def test_all_referenced_meshes_exist(urdf: Path) -> None:
    missing = [
        attr(mesh, "filename") for mesh in load(urdf).iter("mesh")
        if not resolve_mesh(attr(mesh, "filename"), urdf.parent).is_file()
    ]
    assert not missing


def mesh_problem(path: Path) -> str | None:
    """Why the file isn't a valid mesh of the format its extension names, or None."""
    data = path.read_bytes()
    if data.startswith(b"version https://"):
        return "Git LFS pointer instead of mesh data"
    suffix = path.suffix.lower()
    if suffix == ".glb":
        if len(data) < 12:
            return "too short for a glb header"
        magic, version, length = struct.unpack("<4sII", data[:12])
        if magic != b"glTF" or version != 2 or length != len(data):
            return "not a valid glTF 2 binary"
        return None
    if suffix == ".obj":
        lines = data.decode(errors="replace").splitlines()
        vertices = sum(line.startswith("v ") for line in lines)
        faces = sum(line.startswith("f ") for line in lines)
        if vertices < 3 or faces < 1:
            return f"{vertices} vertices and {faces} faces"
        return None
    if suffix == ".stl":
        # Binary: 80-byte header, triangle count, 50 bytes per triangle.
        # The header may itself start with "solid", so check binary first.
        if len(data) >= 84 and len(data) == 84 + 50 * struct.unpack("<I", data[80:84])[0]:
            return None
        if data.lstrip().startswith(b"solid") and b"facet normal" in data:
            return None
        return "neither a valid binary nor ASCII STL"
    return f"no check for {path.suffix!r} files"


def test_meshes_are_valid() -> None:
    meshes = [path for path in REPO.glob("**/meshes/**/*") if path.is_file()]
    assert meshes
    problems = {
        str(path.relative_to(REPO)): problem for path in meshes
        if (problem := mesh_problem(path)) is not None
    }
    assert not problems


@pytest.mark.parametrize("urdf", URDFS, ids=urdf_id)
def test_inertias_are_physically_plausible(urdf: Path) -> None:
    for link in load(urdf).findall("link"):
        inertial = link.find("inertial")
        if inertial is None:
            continue
        mass = float(attr(child(inertial, "mass"), "value"))
        inertia = child(inertial, "inertia")
        ixx, iyy, izz = (float(attr(inertia, k)) for k in ("ixx", "iyy", "izz"))
        name = link.get("name")
        assert mass > 0, name
        assert min(ixx, iyy, izz) > 0, name
        assert ixx + iyy >= izz and ixx + izz >= iyy and iyy + izz >= ixx, name


@pytest.mark.parametrize("urdf", URDFS, ids=urdf_id)
def test_joint_limits_are_plausible(urdf: Path) -> None:
    for joint in load(urdf).findall("joint"):
        if joint.get("type") in ("revolute", "prismatic"):
            limit = joint.find("limit")
            assert limit is not None, joint.get("name")
            assert float(attr(limit, "lower")) < float(attr(limit, "upper")), joint.get("name")


@pytest.mark.parametrize("urdf", URDFS, ids=urdf_id)
def test_commanded_ros2_control_joints_exist(urdf: Path) -> None:
    robot = load(urdf)
    joints = {joint.get("name") for joint in robot.findall("joint")}
    missing = [
        joint.get("name") for system in robot.findall("ros2_control") for joint in system.findall("joint")
        if joint.find("command_interface") is not None and joint.get("name") not in joints
    ]
    assert not missing


def canonical(element: ET.Element, base: Path) -> Canonical:
    """Comparable form of an element; mesh paths resolved to absolute paths."""
    attrs = dict(element.attrib)
    if element.tag == "mesh":
        attrs["filename"] = str(resolve_mesh(attrs["filename"], base))
    return (element.tag, sorted(attrs.items()), [canonical(c, base) for c in element])


@pytest.mark.parametrize("arm", ["robots/mipa-3_8_left_arm/mipa_3_8_left_arm.urdf",
                                 "robots/mipa-3_8_right_arm/mipa_3_8_right_arm.urdf"])
def test_arm_matches_full_robot(arm: str) -> None:
    arm_urdf = REPO / arm
    full_urdf = REPO / "robots/mipa-3_8/mipa-3_8_sim.urdf"
    full = {(e.tag, e.get("name")): e for e in load(full_urdf)}

    for element in load(arm_urdf):
        if element.tag not in ("link", "joint") or element.get("name") == "world":
            continue
        key = (element.tag, element.get("name"))
        assert key in full, f"{key} missing in full robot"
        counterpart = full[key]
        # The arm's root joint hangs off "world" standalone, off the torso in the full robot.
        parent = element.find("parent")
        if parent is not None and parent.get("link") == "world":
            element.remove(parent)
            counterpart.remove(child(counterpart, "parent"))
        assert canonical(element, arm_urdf.parent) == canonical(counterpart, full_urdf.parent), key
