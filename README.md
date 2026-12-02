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

URDF files for Neura's [MiPA robot][1].


Robot kits live under `robots/` and end effectors under `tools/`. MiPA-3.8
ships with BUH-L hands (`tools/buh-l_left/`, `tools/buh-l_right/`) and a
wrist adaptor on each flange. See
[`robots/mipa-3_8/README.md`](robots/mipa-3_8/README.md) for the
mesh-prefix overrides.

## Plain usage

Load the `.urdf` files directly. Mesh paths are relative to the URDF file.

## ROS 2

`neura_mipa_description` is an `ament_cmake` package.

```bash
cd ~/ros2_ws/src
git clone https://github.com/NEURA-Robotics/Neura_MiPA_description.git
cd ~/ros2_ws
rosdep install --from-paths src --ignore-src -y
colcon build --packages-select neura_mipa_description
source install/setup.bash
ros2 launch neura_mipa_description view_mipa.launch.py
```

ROS tools need `package://` mesh paths, so don't load the `.urdf` files.
Run xacro with the mesh prefixes instead:

```bash
xacro $(ros2 pkg prefix --share neura_mipa_description)/robots/mipa-3_8/mipa-3_8.urdf.xacro \
  platform_mesh_prefix:=package://neura_mipa_description/robots/mipa-3_8/ \
  left_arm_mesh_prefix:=package://neura_mipa_description/robots/mipa-3_8_left_arm/ \
  right_arm_mesh_prefix:=package://neura_mipa_description/robots/mipa-3_8_right_arm/ \
  left_hand_mesh_prefix:=package://neura_mipa_description/tools/buh-l_left/ \
  right_hand_mesh_prefix:=package://neura_mipa_description/tools/buh-l_right/
```

In your own xacro, include
`$(find neura_mipa_description)/robots/mipa-3_8/mipa-3_8_macro.urdf.xacro`
and pass the same prefixes to the `mipa_3_8` macro.

## Tests

To run the URDF checks locally:

```bash
sudo apt install liburdfdom-tools   # provides check_urdf
pip install -r tests/requirements.txt
pytest tests
```

After changing a `.xacro` file, regenerate the URDFs with
`./scripts/generate_urdfs.sh` and commit them together.

[1]: https://neura-robotics.com/products/mipa/
