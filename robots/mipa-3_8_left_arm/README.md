# mipa-3_8_left_arm

Left arm geometry for MiPA-3.8: `left_arm_mount_link` flange mesh,
`lbase` through `l_joint7`, fixed `l_link8`, plus wrist `left_arm_cam_link`.

**Mount contract:** `left_arm_mount_joint` is identity onto
`parent_link` (composer `left_arm_link`, already at the slider attach
pose). `lbase_joint` carries the flange offset. Platform
`slide_link_to_left_arm_calib_joint` is only the slider→attach calib
frame. Hand calib is `l_link8_to_left_hand_calib_joint`.

Meshes: `meshes/visual` (`.GLB`, including
`left_arm_mount_link.GLB`) and `meshes/collision` (convex-hull `.obj`).
