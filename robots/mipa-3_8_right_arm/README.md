# mipa-3_8_right_arm

Right arm geometry for MiPA-3.8: `right_arm_mount_link` flange mesh,
`rbase` through `r_joint7`, fixed `r_link8`, plus wrist `right_arm_cam_link`.

**Mount contract:** `right_arm_mount_joint` is identity onto
`parent_link` (composer `right_arm_link`, already at the slider attach
pose). `rbase_joint` carries the flange offset. Platform
`slide_link_to_right_arm_calib_joint` is only the slider→attach calib
frame. Hand calib is `r_link8_to_right_hand_calib_joint`.

**Inertias:** left-arm CoM tensor, mirrored through the
link YZ plane (`x -> -x`; negate `ixy`/`ixz`).

Meshes: `meshes/visual` (`.STL`, including
`right_arm_mount_link.STL`) and `meshes/collision` (convex-hull `.obj`).
