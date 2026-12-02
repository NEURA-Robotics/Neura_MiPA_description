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

### Stock MiPA-3.8 (default arms + BUH-L hands)

From your own top-level robot xacro, include the **macro** (not the composer):

```xml
<robot name="my_bringup" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <xacro:include filename="$(find neura_mipa_description)/robots/mipa-3_8/mipa-3_8_macro.urdf.xacro"/>
  <xacro:mipa_3_8/>
</robot>
```

`mipa_3_8` always brings the stock left/right arms and BUH-L hands. To swap
parts, do **not** call that macro — compose the kits yourself at the attach
frames below.

### Swap hands (keep stock arms)

Include the platform + arms from this package, then mount your own hand
macros on `left_hand_attach_link` / `right_hand_attach_link` (with or without
the wrist adaptor). Example sketch:

```xml
<robot name="mipa_custom_hands" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <!-- Platform + arms (same pieces the full-robot macro uses). -->
  <xacro:include filename="$(find neura_mipa_description)/robots/mipa-3_8/calibration/calibration_offset_default_relative.urdf.xacro"/>
  <xacro:include filename="$(find neura_mipa_description)/robots/mipa-3_8/base.urdf.xacro"/>
  <xacro:include filename="$(find neura_mipa_description)/robots/mipa-3_8/torso.urdf.xacro"/>
  <xacro:include filename="$(find neura_mipa_description)/robots/mipa-3_8_left_arm/left.urdf.xacro"/>
  <xacro:include filename="$(find neura_mipa_description)/robots/mipa-3_8_right_arm/right.urdf.xacro"/>

  <!-- Your hand macros (must create geometry under the palm / tool frame you choose). -->
  <xacro:include filename="$(find my_gripper_pkg)/urdf/my_left_gripper.urdf.xacro"/>
  <xacro:include filename="$(find my_gripper_pkg)/urdf/my_right_gripper.urdf.xacro"/>

  <xacro:mipa_3_8_platform_base mesh_prefix="package://neura_mipa_description/robots/mipa-3_8/"/>

  <link name="torso_link"/>
  <joint name="torso_joint" type="fixed">
    <parent link="torso_attach_link"/>
    <child link="torso_link"/>
  </joint>
  <xacro:mipa_3_8_platform_torso
    mesh_prefix="package://neura_mipa_description/robots/mipa-3_8/"
    parent_link="torso_link"/>

  <link name="left_arm_link"/>
  <joint name="left_arm_attach_joint" type="fixed">
    <parent link="left_arm_attach_link"/>
    <child link="left_arm_link"/>
  </joint>
  <xacro:mipa_3_8_left_arm
    mesh_prefix="package://neura_mipa_description/robots/mipa-3_8_left_arm/"
    parent_link="left_arm_link"/>

  <link name="right_arm_link"/>
  <joint name="right_arm_attach_joint" type="fixed">
    <parent link="right_arm_attach_link"/>
    <child link="right_arm_link"/>
  </joint>
  <xacro:mipa_3_8_right_arm
    mesh_prefix="package://neura_mipa_description/robots/mipa-3_8_right_arm/"
    parent_link="right_arm_link"/>

  <!-- Swap point: parent your grippers at the wrist attach links. -->
  <joint name="left_gripper_mount" type="fixed">
    <parent link="left_hand_attach_link"/>
    <child link="my_left_gripper_base"/>
  </joint>
  <xacro:my_left_gripper/>

  <joint name="right_gripper_mount" type="fixed">
    <parent link="right_hand_attach_link"/>
    <child link="my_right_gripper_base"/>
  </joint>
  <xacro:my_right_gripper/>
</robot>
```

### Swap arms (keep stock hands)

Same idea: keep `mipa_3_8_platform_*`, drop `mipa_3_8_{left,right}_arm`, and
mount arm macros that honor the contract (`parent_link` at the slider attach
pose; expose `left_hand_attach_link` / `right_hand_attach_link`). Then attach
BUH-L (or your hands) the same way the full-robot macro does — flange →
optional adaptor → palm:

```xml
  <!-- After your custom arms have created left_hand_attach_link: -->
  <xacro:include filename="$(find neura_mipa_description)/tools/buh-l_left/buh-l_left.urdf.xacro"/>
  <joint name="left_hand_base_joint" type="fixed">
    <origin xyz="0 0 0" rpy="${pi/2} ${-pi} 0"/>
    <parent link="left_hand_attach_link"/>
    <child link="link_left_hand_base"/>
  </joint>
  <!-- adaptor link + palm joint, then: -->
  <xacro:buh-l_left
    mesh_prefix="package://neura_mipa_description/tools/buh-l_left/"
    palm_link="link_left_palm"/>
```

This package currently ships only the MiPA-3.8 arms and BUH-L hands. Other
arm/hand kits must live in your package (or a future addition here) and match
the attach frames above.

Includes *inside* this package stay relative so source-tree xacro still works.
Override `mesh_prefix` / `*_mesh_prefix` only when you need a different root.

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
