#!/usr/bin/env bash
# Check the installed ROS 2 package: the launch file loads, the robot builds
# with package:// mesh paths, check_urdf accepts it and every mesh resolves.
# Run in a sourced workspace after `colcon build`.
set -euo pipefail
PACKAGE=neura_mipa_description
SHARE=$(ros2 pkg prefix --share "$PACKAGE")
URDF=$(mktemp --suffix=.urdf)

ros2 launch "$PACKAGE" view_mipa.launch.py --show-args

xacro "$SHARE/robots/mipa-3_8/mipa-3_8.urdf.xacro" > "$URDF"
check_urdf "$URDF"

missing=0
for uri in $(grep -o 'package://[^"]*' "$URDF" | sort -u); do
  [ -f "$SHARE/${uri#package://$PACKAGE/}" ] || { echo "Missing mesh: $uri"; missing=1; }
done
exit $missing
