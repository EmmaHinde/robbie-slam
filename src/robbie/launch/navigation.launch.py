#!/usr/bin/env python3
"""
Starts the Nav2 stack (planner, controller, costmaps, bt_navigator, ...)
plus RViz configured for setting nav goals.

Two modes:
  1. Navigate while still building the map (no pre-saved map needed):
       ros2 launch robbie navigation.launch.py slam:=true

  2. Navigate against a previously saved map:
       ros2 launch robbie navigation.launch.py slam:=false map:=/path/to/my_map.yaml

Run gazebo.launch.py first, in a separate terminal, either way.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    pkg_share = get_package_share_directory('robbie')
    nav2_bringup_share = get_package_share_directory('nav2_bringup')

    default_params = os.path.join(pkg_share, 'config', 'nav2_params.yaml')

    params_file_arg = DeclareLaunchArgument(
        'params_file', default_value=default_params,
        description='Full path to the nav2 parameters file'
    )
    use_sim_time_arg = DeclareLaunchArgument('use_sim_time', default_value='True')
    slam_arg = DeclareLaunchArgument(
        'slam', default_value='True',
        description='Run slam_toolbox live instead of a static map + amcl'
    )
    map_arg = DeclareLaunchArgument(
        'map', default_value='',
        description='Full path to a saved map .yaml (only used when slam:=false)'
    )
    autostart_arg = DeclareLaunchArgument('autostart', default_value='True')
    rviz_arg = DeclareLaunchArgument('rviz', default_value='True')

    nav2_bringup = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup_share, 'launch', 'bringup_launch.py')
        ),
        launch_arguments={
            'params_file': LaunchConfiguration('params_file'),
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            'slam': LaunchConfiguration('slam'),
            'map': LaunchConfiguration('map'),
            'autostart': LaunchConfiguration('autostart'),
        }.items()
    )

    nav2_rviz = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup_share, 'launch', 'rviz_launch.py')
        ),
        launch_arguments={
            'use_sim_time': LaunchConfiguration('use_sim_time'),
        }.items(),
        condition=IfCondition(LaunchConfiguration('rviz')),
    )

    return LaunchDescription([
        params_file_arg,
        use_sim_time_arg,
        slam_arg,
        map_arg,
        autostart_arg,
        rviz_arg,
        nav2_bringup,
        nav2_rviz,
        
    ])
