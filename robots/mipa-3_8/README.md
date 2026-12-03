# mipa-3_8

Platform geometry for MiPA-3.8:

- Modular xacro: `base.urdf.xacro`, `torso.urdf.xacro` (platform-owned
  arm flange on `slide_link_to_*_arm_calib_joint`; flange mount meshes
  live on the arm packages as `*_arm_mount_link`)
- Full-robot macro: `mipa-3_8_macro.urdf.xacro` (`mipa_3_8`:
  base+torso+selectable arms/hands; defaults `arm_name:=mipa-3_8`,
  `hand_name:=buh-l`, `hand_pkg:=neura_mipa_description`, or `none` on
  arm/hand names to omit)
- Full-robot composer: `mipa-3_8.urdf.xacro` (calls `mipa_3_8`)
- Meshes: `meshes/{visual,collision}/` (visuals `.glb`, collision
  convex-hull `.obj`)
- Ready dumps: `mipa-3_8.urdf`, `mipa-3_8_extrinsics.urdf`
- Body/wrist camera links: `front_upper_cam_link`, `front_lower_cam_link`, …,
  `left_arm_cam_link` / `right_arm_cam_link`. Chassis cameras are
  `chassis_*_camera_link`.

Arm geometry is in siblings `../mipa-3_8_left_arm/` and
`../mipa-3_8_right_arm/` (meshes + kinematics, wrist cameras,
`*_arm_mount_link` flange meshes; right arm inertias X-mirrored).
Hands are in `../../tools/buh-l_left/` and `../../tools/buh-l_right/`,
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
# writes mipa-3_8.urdf, mipa-3_8_extrinsics.urdf and both arm URDFs
```

Mesh paths default to `package://neura_mipa_description/...`.
