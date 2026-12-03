"""Show the MiPA robot in RViz with sliders for the joints."""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, SetEnvironmentVariable
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare

PACKAGE = "neura_mipa_description"


def generate_launch_description() -> LaunchDescription:
    """Launch RSP, joint sliders, and RViz for the stock MiPA composer."""
    share = FindPackageShare(PACKAGE)
    software_gl = LaunchConfiguration("software_gl")
    robot_description = ParameterValue(
        Command([
            "xacro ",
            PathJoinSubstitution([share, "robots", "mipa-3_8", "mipa-3_8.urdf.xacro"]),
        ]),
        value_type=str,
    )
    # Same description dict MoveIt RViz gets: RSP publishes it, RViz also
    # receives it as a parameter (MotionPlanning-style) for late subscribers.
    description = {"robot_description": robot_description}
    return LaunchDescription([
        DeclareLaunchArgument(
            "software_gl",
            default_value="false",
            description=(
                "Set LIBGL_ALWAYS_SOFTWARE=1. Off by default to match "
                "mipa_moveit_config demo / GPU hosts; enable in broken-GL containers."
            ),
        ),
        SetEnvironmentVariable(
            name="LIBGL_ALWAYS_SOFTWARE",
            value="1",
            condition=IfCondition(software_gl),
        ),
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            parameters=[description],
        ),
        Node(package="joint_state_publisher_gui", executable="joint_state_publisher_gui"),
        Node(
            package="rviz2",
            executable="rviz2",
            arguments=["-d", PathJoinSubstitution([share, "rviz", "view.rviz"])],
            parameters=[description],
        ),
    ])
