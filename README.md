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

ROS 2 URDF / xacro for Neura's [MiPA robots][1]. Package name:
`neura_mipa_description`.

This package is the home for MiPA robot descriptions. Every MiPA model
shares the same kit layout and attach contract below; future models are
added as sibling folders under `robots/` (and matching tools).

**Currently shipped:** only **MiPA-3.8**. In paths and xacro identifiers
that model is spelled `mipa-3_8` (for example
`robots/mipa-3_8/`, macro `mipa_3_8`). Substitute that for `<model>` in
the commands and paths in this README until more models land.

## Install

Meshes and the Isaac Sim USD meshes are stored with [Git LFS](https://git-lfs.com). Install the client
once, then pull the real mesh blobs (without this, checkout leaves small
pointer files and RViz cannot load visuals).

```bash
# Once per machine (Debian/Ubuntu):
sudo apt install git-lfs
git lfs install

cd ~/ros2_ws/src
git clone https://github.com/NEURA-Robotics/Neura_MiPA_description.git
cd Neura_MiPA_description
git lfs pull
cd ~/ros2_ws
rosdep install -i --from-path src --rosdistro $ROS_DISTRO -y
colcon build --packages-select neura_mipa_description
source install/setup.bash
```

If meshes were already cloned as pointers, run `git lfs pull` in the
package repo, then rebuild and `source install/setup.bash` again so the
install share picks up the real files.

## How MiPA is structured

Each MiPA is assembled from kit roles. Every role is its own folder of
xacro macros + meshes; the full-robot macro wires them together at fixed
attach frames. Robot kits live under `robots/`; end effectors under
`tools/`. Stock models ship with Neura Hands and a wrist adaptor on each
flange. Per-model notes live under `robots/<model>/README.md`.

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
| Platform base | `robots/<model>/` | platform base macro | (root) |
| Platform torso | `robots/<model>/` | platform torso macro | `torso_link` |
| Left arm | `robots/<model>_left_arm/` | left-arm macro | `left_arm_attach_link` (via `left_arm_link`) |
| Right arm | `robots/<model>_right_arm/` | right-arm macro | `right_arm_attach_link` (via `right_arm_link`) |
| Left hand | `tools/<hand>_left/` | left-hand macro | `left_hand_attach_link` (via wrist adaptor) |
| Right hand | `tools/<hand>_right/` | right-hand macro | `right_hand_attach_link` (via wrist adaptor) |

**Attach contract**

- Arms take `parent_link` already at the slider attach pose; the arm’s
  `*_arm_mount_joint` is identity onto that parent, and `*base_joint`
  carries the flange offset. The arm creates `*_hand_attach_link` at the
  wrist.
- Hands hang off `*_hand_attach_link`. The stock full-robot macro inserts a
  Ø50×30 mm wrist adaptor (`link_*_hand_base`) between flange and palm.
- Kit meshes use `package://…/meshes/...` URIs hardcoded in each kit.

```
robots/
  <model>/                 # base, torso, composer + full-robot macro
    calibration/cameras/   # camera_info per camera type
    usd/                   # Isaac Sim USD + ROS 2 layer
  <model>_left_arm/        # left arm kinematics + meshes
  <model>_right_arm/       # right arm kinematics + meshes
tools/
  <hand>_left/             # left hand
  <hand>_right/            # right hand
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
| `software_gl` | `false` | Set `LIBGL_ALWAYS_SOFTWARE=1`. Off by default (same as `mipa_moveit_config` demo). Use `software_gl:=true` if GL init segfaults in a container. |

## Composer vs macro

| File | Role |
|---|---|
| `robots/<model>/<model>.urdf.xacro` | **Composer** — standalone top-level `<robot>`. Use this for launch, RViz, and URDF dumps. |
| `robots/<model>/<model>_macro.urdf.xacro` | **Macro** — defines the full-robot xacro so another package can instantiate the assembly inside *its* `<robot>`. |

Do not `<xacro:include>` the composer from another robot xacro: that nests a
second `<robot>`, which is invalid. Include the macro and call it instead.

MiPA is a full standalone robot, not a sub-mechanism. The macro is an API for
downstream composers, not a way to mount MiPA under a different robot.

## Expand the URDF

Mesh paths use `package://neura_mipa_description/...`. After the package is
built and sourced, expand the **composer**:

```bash
xacro $(ros2 pkg prefix --share neura_mipa_description)/robots/<model>/<model>.urdf.xacro
```

The composer's defaults give the simulation robot, which is also the committed
`robots/<model>/<model>_sim.urdf`:

| Arg | Default | Adds |
|---|---|---|
| `use_camera_extrinsics` | `true` | The frames the camera drivers publish on the real robot (`<camera>_color_optical_frame`, ...), from `camera_extrinsics.urdf.xacro`. Turn off when the drivers run, since they publish the same frames. |
| `use_isaac_ros2_control` | `true` | The Isaac Sim `ros2_control` hardware (`topic_based_ros2_control/TopicBasedSystem`), from `isaac.ros2_control.urdf.xacro`. Turn off for other hardware. |

```bash
xacro $(ros2 pkg prefix --share neura_mipa_description)/robots/<model>/<model>.urdf.xacro \
  use_camera_extrinsics:=false use_isaac_ros2_control:=false
```

The full-robot macro takes the same two parameters, both `false` by default.

Committed `.urdf` dumps are regenerated from xacro:

```bash
./scripts/generate_urdfs.sh
```

## Isaac Sim

`robots/<model>/usd/` holds the robot as a layered USD package (an
interface layer with its `payloads/`: meshes, physics, cameras) and a ROS 2
layer that publishes its joint states, odometry and camera images and
subscribes to the commands of the `ros2_control` hardware
in the URDF. `robots/<model>/calibration/cameras/` holds one `camera_info`
per camera type, the mean of the units NEURA measured, shared by the cameras
of that type. See `robots/<model>/usd/README.md`.

## Examples

The full-robot macro selects arm kits in this package with `arm_name`, and
hand kits from any ROS package with `hand_name` + `hand_pkg`. Use `none` to
omit a role. Hands require an arm kit so `*_hand_attach_link` exists.

| Arg | Meaning |
|---|---|
| `arm_name` | Resolves `robots/<arm_name>_{left,right}_arm/mount.urdf.xacro` in this package (`none` to omit) |
| `hand_name` | Kit folder name under `tools/` (`none` to omit) |
| `hand_pkg` | ROS package that owns `tools/<hand_name>_{left,right}/mount.urdf.xacro` (default `neura_mipa_description`) |

New hand kit = those `mount.urdf.xacro` files (plus meshes/macros) in
`hand_pkg`. The full-robot macro includes them by name; you do not edit the
model macro. Hand kits own their `package://…` mesh URIs.

The full-robot xacro name is the model id with hyphens turned into
underscores (folder `mipa-3_8` → macro `mipa_3_8`). Examples below use
`MODEL` for that name.

### Stock model

From your own top-level robot xacro, include the **macro** (not the composer):

```xml
<robot name="my_bringup" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <xacro:include filename="$(find neura_mipa_description)/robots/<model>/<model>_macro.urdf.xacro"/>
  <xacro:MODEL/>
</robot>
```

### Arms without hands (open flanges)

```xml
<xacro:MODEL hand_name="none"/>
```

Or via the composer:

```bash
xacro $(ros2 pkg prefix --share neura_mipa_description)/robots/<model>/<model>.urdf.xacro \
  hand_name:=none
```

### Platform only (no arms)

```xml
<xacro:MODEL arm_name="none" hand_name="none"/>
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
`right_hand_attach_link` and hardcode its own `package://…` mesh paths. Then:

```xml
<xacro:MODEL hand_name="my_gripper" hand_pkg="my_hand_description"/>
```

```bash
xacro $(ros2 pkg prefix --share neura_mipa_description)/robots/<model>/<model>.urdf.xacro \
  hand_name:=my_gripper hand_pkg:=my_hand_description
```

Stock hands (`hand_pkg:=neura_mipa_description`) keep relative includes so
source-tree dumps work without ROS.

### Future in-repo arm kits

Add `robots/<name>_{left,right}_arm/mount.urdf.xacro`, then:

```xml
<xacro:MODEL arm_name="my_arm" hand_name="neura_hand"/>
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
