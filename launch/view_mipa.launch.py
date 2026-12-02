"""Show the MiPA robot in RViz with sliders for the joints."""
from launch import LaunchDescription
from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare

PACKAGE = "neura_mipa_description"


def generate_launch_description() -> LaunchDescription:
    share = FindPackageShare(PACKAGE)
    robot_description = ParameterValue(
        Command([
            "xacro ", PathJoinSubstitution([share, "robots", "mipa-3_8", "mipa-3_8.urdf.xacro"]),
            f" platform_mesh_prefix:=package://{PACKAGE}/robots/mipa-3_8/",
            f" left_arm_mesh_prefix:=package://{PACKAGE}/robots/mipa-3_8_left_arm/",
            f" right_arm_mesh_prefix:=package://{PACKAGE}/robots/mipa-3_8_right_arm/",
            f" left_hand_mesh_prefix:=package://{PACKAGE}/tools/buh-l_left/",
            f" right_hand_mesh_prefix:=package://{PACKAGE}/tools/buh-l_right/",
        ]),
        value_type=str,
    )
    return LaunchDescription([
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            parameters=[{"robot_description": robot_description}],
        ),
        Node(package="joint_state_publisher_gui", executable="joint_state_publisher_gui"),
        Node(
            package="rviz2",
            executable="rviz2",
            arguments=["-d", PathJoinSubstitution([share, "rviz", "view.rviz"])],
        ),
    ])
