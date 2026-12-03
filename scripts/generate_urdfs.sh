#!/usr/bin/env bash
# Regenerate the committed .urdf files from their .xacro sources.
# Requires xacro (ROS, or `pip install xacro`).
set -euo pipefail
cd "$(dirname "$0")/.."

(cd robots/mipa-3_8 && xacro mipa-3_8.urdf.xacro -o mipa-3_8.urdf)
(cd robots/mipa-3_8 && xacro mipa-3_8.urdf.xacro use_gemini_extrinsics:=true -o mipa-3_8_extrinsics.urdf)
(cd robots/mipa-3_8_left_arm && xacro mipa_3_8_left_arm.urdf.xacro -o mipa_3_8_left_arm.urdf)
(cd robots/mipa-3_8_right_arm && xacro mipa_3_8_right_arm.urdf.xacro -o mipa_3_8_right_arm.urdf)
