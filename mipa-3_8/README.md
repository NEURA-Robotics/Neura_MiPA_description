# mipa-3_8

Platform geometry for MiPA-3.8:

- Modular xacro: `base.urdf.xacro`, `torso.urdf.xacro` (platform-owned
  arm flange on `slide_link_to_*_arm_calib_joint`; flange mount meshes
  live on the arm packages as `*_arm_mount_link`)
- Full-robot macro: `mipa-3_8_macro.urdf.xacro` (`mipa_3_8`: base+torso+arms,
  no end effectors)
- Full-robot composer: `mipa-3_8.urdf.xacro` (calls `mipa_3_8`)
- Meshes: published under `meshes/{visual,collision}/`
- Ready dumps: `mipa-3_8.urdf`, `mipa-3_8_extrinsics.urdf`
- Body/wrist camera links: `front_upper_cam_link`, `front_lower_cam_link`, …,
  `left_arm_cam_link` / `right_arm_cam_link`. Chassis cameras are
  `chassis_*_camera_link`.

Arm geometry is in siblings `mipa-3_8_left_arm/` and
`mipa-3_8_right_arm/` (meshes + kinematics, wrist cameras,
`*_arm_mount_link` flange meshes; right arm inertias X-mirrored).

Regenerate dumps (from repo root; requires `xacro`, e.g. `pip install xacro`):

```bash
./scripts/generate_urdfs.sh
# writes mipa-3_8.urdf, mipa-3_8_extrinsics.urdf and both arm URDFs
```

Mesh paths are relative to the generated URDF by default. To use other
paths (e.g. `package://` URIs), override the prefixes:

```bash
xacro mipa-3_8.urdf.xacro \
  platform_mesh_prefix:=<path>/mipa-3_8/ \
  left_arm_mesh_prefix:=<path>/mipa-3_8_left_arm/ \
  right_arm_mesh_prefix:=<path>/mipa-3_8_right_arm/
```

## Adding an end effector

The robot ships without hands or grippers. Each arm ends in a fixed
attach frame, `left_hand_attach_link` / `right_hand_attach_link`. To add an
end effector, write your own top-level xacro that calls the `mipa_3_8`
macro and attaches your hand or gripper to these links:

```xml
<?xml version="1.0"?>
<robot name="mipa_with_my_gripper" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <xacro:include filename="<path>/mipa-3_8/mipa-3_8_macro.urdf.xacro"/>
  <xacro:include filename="my_gripper.urdf.xacro"/>

  <xacro:mipa_3_8
    platform_mesh_prefix="<path>/mipa-3_8/"
    left_arm_mesh_prefix="<path>/mipa-3_8_left_arm/"
    right_arm_mesh_prefix="<path>/mipa-3_8_right_arm/"/>

  <xacro:my_gripper prefix="left_" parent="left_hand_attach_link"/>
  <xacro:my_gripper prefix="right_" parent="right_hand_attach_link"/>
</robot>
```
