cmake_minimum_required(VERSION 3.16)
project(neura_mipa_description)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY launch rviz mipa-3_8 mipa-3_8_left_arm mipa-3_8_right_arm
  DESTINATION share/${PROJECT_NAME}
  # STL meshes are unused by the URDFs; kept in the repo for non-ROS use.
  REGEX "\\.(stl|STL)$" EXCLUDE
)

ament_package()
