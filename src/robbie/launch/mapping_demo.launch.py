#!/usr/bin/env python3
"""
One-shot mapping demo: Gazebo + robot + slam_toolbox + RViz (with a Map display).

  ros2 launch robbie mapping_demo.launch.py

Then drive the robot around (teleop_twist_keyboard, demo_square.py, or
manual /cmd_vel) to build the map, and save it when you're happy with it:

  ros2 run nav2_map_server map_saver_cli -f ~/my_map
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('robbie')

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_share, 'launch', 'gazebo.launch.py')
        ),
        launch_arguments={'rviz': 'false'}.items()
    )

    slam = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_share, 'launch', 'slam.launch.py')
        )
    )

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', os.path.join(pkg_share, 'rviz', 'slam.rviz')],
        parameters=[{'use_sim_time': True}],
    )

    return LaunchDescription([
        gazebo,
        slam,
        rviz_node,
    ])
