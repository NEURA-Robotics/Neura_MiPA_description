cmake_minimum_required(VERSION 3.16)
project(neura_mipa_description)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY launch rviz robots tools
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
