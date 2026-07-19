cmake_minimum_required(VERSION 3.8)
project(robbie)

find_package(ament_cmake REQUIRED)

# Install directories that are needed at runtime
install(DIRECTORY
  robbie/urdf
  robbie/launch
  robbie/config
  robbie/worlds
  robbie/rviz
  DESTINATION share/${PROJECT_NAME}/
)

# Install python demo/utility scripts as executables
install(PROGRAMS
  robbie/scripts/demo_square.py
  robbie/scripts/demo_teleop_watch.py
  DESTINATION lib/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
