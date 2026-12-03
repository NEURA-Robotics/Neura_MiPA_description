<p align="center">
  <img src="MiPA_Gen3.png" alt="MiPA" width="40%">
</p>

<h1 align="center">Neura MiPA description</h1>

<p align="center">
  <a href="https://github.com/NEURA-Robotics/Neura_MiPA_description/actions/workflows/test.yml">
    <img src="https://github.com/NEURA-Robotics/Neura_MiPA_description/actions/workflows/test.yml/badge.svg" alt="URDF integrity">
  </a>
  <a href="https://github.com/NEURA-Robotics/Neura_MiPA_description/actions/workflows/ros-humble.yml">
    <img src="https://github.com/NEURA-Robotics/Neura_MiPA_description/actions/workflows/ros-humble.yml/badge.svg" alt="ROS 2 Humble">
  </a>
  <a href="https://github.com/NEURA-Robotics/Neura_MiPA_description/actions/workflows/ros-jazzy.yml">
    <img src="https://github.com/NEURA-Robotics/Neura_MiPA_description/actions/workflows/ros-jazzy.yml/badge.svg" alt="ROS 2 Jazzy">
  </a>
  <a href="https://github.com/NEURA-Robotics/Neura_MiPA_description/actions/workflows/ros-lyrical.yml">
    <img src="https://github.com/NEURA-Robotics/Neura_MiPA_description/actions/workflows/ros-lyrical.yml/badge.svg" alt="ROS 2 Lyrical">
  </a>
  <a href="https://opensource.org/licenses/Apache-2.0">
    <img src="https://img.shields.io/badge/License-Apache_2.0-pink.svg" alt="License">
  </a>
</p>

ROS 2 URDF / xacro for Neura's [MiPA robot][1]. Package name:
`neura_mipa_description`.

Robot kits live under `robots/` and end effectors under `tools/`. MiPA-3.8
ships with BUH-L hands (`tools/buh-l_left/`, `tools/buh-l_right/`) and a
wrist adaptor on each flange. See
[`robots/mipa-3_8/README.md`](robots/mipa-3_8/README.md) for kit details.

## Install

```bash
cd ~/ros2_ws/src
git clone https://github.com/NEURA-Robotics/Neura_MiPA_description.git
cd ~/ros2_ws
rosdep install -i --from-path src --rosdistro $ROS_DISTRO -y
colcon build --packages-select neura_mipa_description
source install/setup.bash
```

## How MiPA is structured

MiPA-3.8 is assembled from four kit roles. Each role is its own folder of
xacro macros + meshes; the full-robot macro wires them together at fixed
attach frames.

```
base_footprint
└── base_link                    # mobile base (wheels, chassis cams, radars)
    └── … → torso_attach_link
        └── torso_link / slide_link   # prismatic lift + body cameras
            ├── left_arm_attach_link  → left arm → left_hand_attach_link  → hand
            └── right_arm_attach_link → right arm → right_hand_attach_link → hand
```

| Role | Folder | Macro | Mounts on |
|---|---|---|---|
| Platform base | `robots/mipa-3_8/` | `mipa_3_8_platform_base` | (root) |
| Platform torso | `robots/mipa-3_8/` | `mipa_3_8_platform_torso` | `torso_link` |
| Left arm | `robots/mipa-3_8_left_arm/` | `mipa_3_8_left_arm` | `left_arm_attach_link` (via `left_arm_link`) |
| Right arm | `robots/mipa-3_8_right_arm/` | `mipa_3_8_right_arm` | `right_arm_attach_link` (via `right_arm_link`) |
| Left hand | `tools/buh-l_left/` | `buh-l_left` | `left_hand_attach_link` (via wrist adaptor) |
| Right hand | `tools/buh-l_right/` | `buh-l_right` | `right_hand_attach_link` (via wrist adaptor) |

**Attach contract**

- Arms take `parent_link` already at the slider attach pose; the arm’s
  `*_arm_mount_joint` is identity onto that parent, and `*base_joint`
  carries the flange offset. The arm creates `*_hand_attach_link` at the
  wrist.
- Hands hang off `*_hand_attach_link`. The stock full-robot macro inserts a
  Ø50×30 mm wrist adaptor (`link_*_hand_base`) between flange and palm.
- Mesh paths are `${mesh_prefix}meshes/...` with
  `package://neura_mipa_description/...` defaults.

```
robots/
  mipa-3_8/              # base, torso, composer + full-robot macro
  mipa-3_8_left_arm/     # left arm kinematics + meshes
  mipa-3_8_right_arm/    # right arm kinematics + meshes
tools/
  buh-l_left/            # left BUH-L hand
  buh-l_right/           # right BUH-L hand
launch/view_mipa.launch.py
rviz/view.rviz
```

## RViz (URDF only)

Joint sliders + robot model — no MoveIt planning:

```bash
ros2 launch neura_mipa_description view_mipa.launch.py
```

List launch args:

```bash
ros2 launch neura_mipa_description view_mipa.launch.py -s
```

Useful args:

| Arg | Default | Meaning |
|---|---|---|
| `software_gl` | `true` | Set `LIBGL_ALWAYS_SOFTWARE=1` (helps RViz in many containers). Use `software_gl:=false` on a native GPU. |

## Composer vs macro

| File | Role |
|---|---|
| `robots/mipa-3_8/mipa-3_8.urdf.xacro` | **Composer** — standalone top-level `<robot>`. Use this for launch, RViz, and URDF dumps. |
| `robots/mipa-3_8/mipa-3_8_macro.urdf.xacro` | **Macro** — defines `mipa_3_8` so another package can instantiate the assembly inside *its* `<robot>`. |

Do not `<xacro:include>` the composer from another robot xacro: that nests a
second `<robot>`, which is invalid. Include the macro and call it instead.

MiPA is a full standalone robot, not a sub-mechanism. The macro is an API for
downstream composers, not a way to mount MiPA under a different robot.

## Expand the URDF

Mesh paths default to `package://neura_mipa_description/...`. After the
package is built and sourced, expand the **composer**:

```bash
xacro $(ros2 pkg prefix --share neura_mipa_description)/robots/mipa-3_8/mipa-3_8.urdf.xacro
```

Gemini optical frames (extrinsics dump):

```bash
xacro $(ros2 pkg prefix --share neura_mipa_description)/robots/mipa-3_8/mipa-3_8.urdf.xacro \
  use_gemini_extrinsics:=true
```

Committed `.urdf` dumps are regenerated from xacro:

```bash
./scripts/generate_urdfs.sh
```

## Examples

`mipa_3_8` selects arm kits in this package with `arm_name`, and hand kits
from any ROS package with `hand_name` + `hand_pkg` (defaults `mipa-3_8` +
`buh-l` in `neura_mipa_description`). Use `none` to omit a role. Hands
require an arm kit so `*_hand_attach_link` exists.

| Arg | Values today | Meaning |
|---|---|---|
| `arm_name` | `mipa-3_8`, `none` | Resolves `robots/<arm_name>_{left,right}_arm/mount.urdf.xacro` in this package |
| `hand_name` | `buh-l`, `none` | Kit folder name under `tools/` |
| `hand_pkg` | `neura_mipa_description` | ROS package that owns `tools/<hand_name>_{left,right}/mount.urdf.xacro` |

New hand kit = those `mount.urdf.xacro` files (plus meshes/macros) in
`hand_pkg`. The full-robot macro includes them by name; you do not edit
`mipa-3_8_macro`. Mesh prefixes default to
`package://<hand_pkg>/tools/<hand_name>_{left,right}/`.

### Stock MiPA-3.8

From your own top-level robot xacro, include the **macro** (not the composer):

```xml
<robot name="my_bringup" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <xacro:include filename="$(find neura_mipa_description)/robots/mipa-3_8/mipa-3_8_macro.urdf.xacro"/>
  <xacro:mipa_3_8/>
</robot>
```

### Arms without hands (open flanges)

```xml
<xacro:mipa_3_8 hand_name="none"/>
```

Or via the composer:

```bash
xacro $(ros2 pkg prefix --share neura_mipa_description)/robots/mipa-3_8/mipa-3_8.urdf.xacro \
  hand_name:=none
```

### Platform only (no arms)

```xml
<xacro:mipa_3_8 arm_name="none" hand_name="none"/>
```

### Hands from another package

Ship the same layout in your package (must be on the ament index — build and
`source` that workspace; `hand_pkg` resolves with `$(find)`):

```
my_hand_description/
  tools/
    my_gripper_left/mount.urdf.xacro
    my_gripper_right/mount.urdf.xacro
```

Each mount must attach under `left_hand_attach_link` /
`right_hand_attach_link` and may use the xacro property
`neura_ee_mesh_prefix` (set by the full-robot macro before include). Then:

```xml
<xacro:mipa_3_8 hand_name="my_gripper" hand_pkg="my_hand_description"/>
```

```bash
xacro $(ros2 pkg prefix --share neura_mipa_description)/robots/mipa-3_8/mipa-3_8.urdf.xacro \
  hand_name:=my_gripper hand_pkg:=my_hand_description
```

Stock hands (`hand_pkg:=neura_mipa_description`) keep relative includes so
source-tree dumps work without ROS. Override
`left_hand_mesh_prefix` / `right_hand_mesh_prefix` only when the mesh root is
not `package://<hand_pkg>/tools/<hand_name>_{left,right}/`.

### Future in-repo arm kits

Add `robots/<name>_{left,right}_arm/mount.urdf.xacro`, then:

```xml
<xacro:mipa_3_8 arm_name="my_arm" hand_name="buh-l"/>
```

Out-of-tree **arms** are not selected by name yet: compose them on
`left_arm_attach_link` / `right_arm_attach_link`, or contribute mounts under
`robots/` here.

## Tests

```bash
sudo apt install liburdfdom-tools   # provides check_urdf
pip install -r tests/requirements.txt
pytest tests
```

After changing a `.xacro` file, regenerate the URDFs with
`./scripts/generate_urdfs.sh` and commit them together.

Installed-package smoke check (sourced workspace after `colcon build`):

```bash
./scripts/check_ros_package.sh
```

[1]: https://neura-robotics.com/products/mipa/
