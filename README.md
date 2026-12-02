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

## Expand the URDF

Mesh paths default to `package://neura_mipa_description/...`. After the
package is built and sourced:

```bash
xacro $(ros2 pkg prefix --share neura_mipa_description)/robots/mipa-3_8/mipa-3_8.urdf.xacro
```

Gemini optical frames (extrinsics dump):

```bash
xacro $(ros2 pkg prefix --share neura_mipa_description)/robots/mipa-3_8/mipa-3_8.urdf.xacro \
  use_gemini_extrinsics:=true
```

## Use from another package

Include the full-robot macro with `$(find …)` (same pattern as
`mipa_description`):

```xml
<xacro:include filename="$(find neura_mipa_description)/robots/mipa-3_8/mipa-3_8_macro.urdf.xacro"/>
<xacro:mipa_3_8/>
```

Override mesh prefixes only when you need a different root. Includes
*inside* this package stay relative so source-tree xacro still works.

## Layout

```
robots/
  mipa-3_8/              # base + torso + full-robot composer / macro
  mipa-3_8_left_arm/     # left arm kinematics + meshes
  mipa-3_8_right_arm/    # right arm kinematics + meshes
tools/
  buh-l_left/            # left BUH-L hand
  buh-l_right/           # right BUH-L hand
launch/view_mipa.launch.py
rviz/view.rviz
```

Committed `.urdf` dumps are regenerated from xacro:

```bash
./scripts/generate_urdfs.sh
```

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
