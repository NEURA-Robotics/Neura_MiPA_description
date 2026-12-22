# mipa-3_8

Platform geometry for MiPA-3.8:

- Modular xacro: `base.urdf.xacro`, `torso.urdf.xacro` (platform-owned
  arm flange on `slide_link_to_*_arm_calib_joint`; flange mount meshes
  live on the arm packages as `*_arm_mount_link`)
- Full-robot macro: `mipa-3_8_macro.urdf.xacro` (`mipa_3_8`:
  base+torso+selectable arms/hands; defaults `arm_name:=mipa-3_8`,
  `hand_name:=neura_hand`, `hand_pkg:=neura_mipa_description`, or `none` on
  arm/hand names to omit)
- Full-robot composer: `mipa-3_8.urdf.xacro` (calls `mipa_3_8`)
- Meshes: `meshes/{visual,collision}/` (visuals `.glb`, collision
  convex-hull `.obj`)
- Ready dump: `mipa-3_8_sim.urdf`, the simulation robot: the composer's
  defaults `use_camera_extrinsics:=true` and `use_isaac_ros2_control:=true`
- Body/wrist camera links: `front_upper_cam_link`, `front_lower_cam_link`, …,
  `left_arm_cam_link` / `right_arm_cam_link`. Chassis cameras are
  `chassis_*_camera_link`.
- Camera driver frames: `camera_extrinsics.urdf.xacro`
  (`mipa_3_8_camera_extrinsics`). The body camera mounts were measured on
  mipa_3804; the chassis and wrist camera mounts are nominal.
- Isaac Sim ros2_control hardware: `isaac.ros2_control.urdf.xacro`
  (`mipa_3_8_isaac_ros2_control`)
- Isaac Sim USD package (`mipa-3_8.usda` with `payloads/`) and ROS 2 layer:
  `usd/` (see `usd/README.md`); one
  `camera_info` per camera type (`orbbec_335lg`, `fisheye_shf5g`):
  `calibration/cameras/`

Arm geometry is in siblings `../mipa-3_8_left_arm/` and
`../mipa-3_8_right_arm/` (meshes + kinematics, wrist cameras,
`*_arm_mount_link` flange meshes; right arm inertias X-mirrored).
Hands are in `../../tools/neura_hand_left/` and `../../tools/neura_hand_right/`,
attached through a Ø50×30 mm wrist adaptor on `left_hand_attach_link` /
`right_hand_attach_link`.

## RViz (URDF only)

From a sourced workspace:

```bash
ros2 launch neura_mipa_description view_mipa.launch.py
```

## Regenerate dumps

From the package root (requires `xacro`, e.g. `pip install xacro`):

```bash
./scripts/generate_urdfs.sh
# writes mipa-3_8_sim.urdf and both arm URDFs
```

Mesh paths default to `package://neura_mipa_description/...`.
