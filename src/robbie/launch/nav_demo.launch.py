#!/usr/bin/env python3
"""
One-shot navigation demo: Gazebo + robot + Nav2 + RViz's nav-goal view.

Navigate while mapping live (no saved map needed):
  ros2 launch robbie nav_demo.launch.py

Navigate against a previously saved map:
  ros2 launch robbie nav_demo.launch.py slam:=false map:=/path/to/my_map.yaml

In RViz: if slam:=false, set the "2D Pose Estimate" first so amcl can
localize; then use "2D Goal Pose" to send Nav2 a target.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    pkg_share = get_package_share_directory('robbie')

    slam_arg = DeclareLaunchArgument('slam', default_value='true')
    map_arg = DeclareLaunchArgument('map', default_value='')

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_share, 'launch', 'gazebo.launch.py')
        ),
        launch_arguments={'rviz': 'false'}.items()
    )

    navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_share, 'launch', 'navigation.launch.py')
        ),
        launch_arguments={
            'slam': LaunchConfiguration('slam'),
            'map': LaunchConfiguration('map'),
            'rviz': 'true',
        }.items()
    )

    return LaunchDescription([
        slam_arg,
        map_arg,
        gazebo,
        navigation,
    ])
