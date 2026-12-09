cmake_minimum_required(VERSION 3.8)
project(trc_mapping)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY
    launch
    config
    maps
  DESTINATION share/${PROJECT_NAME}
)

install(
  PROGRAMS
    scripts/start_explorer.py
    scripts/delivery_node.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
