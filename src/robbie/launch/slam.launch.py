#!/usr/bin/env python3
"""
Starts slam_toolbox in online-async mapping mode. This builds a map from
/scan + the odom->base_link TF, and publishes the map->odom TF.

Run the simulation first, then this, in a separate terminal:
  ros2 launch robbie gazebo.launch.py
  ros2 launch robbie slam.launch.py

Drive the robot around (teleop or demo_square.py) to build up the map,
then save it with:
  ros2 run nav2_map_server map_saver_cli -f ~/my_map
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    pkg_share = get_package_share_directory('robbie')
    slam_toolbox_share = get_package_share_directory('slam_toolbox')

    default_params = os.path.join(pkg_share, 'config', 'slam_toolbox_params.yaml')

    params_file_arg = DeclareLaunchArgument(
        'slam_params_file', default_value=default_params,
        description='Full path to the slam_toolbox parameters file'
    )
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time', default_value='true'
    )

    slam_toolbox = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(slam_toolbox_share, 'launch', 'online_async_launch.py')
        ),
        launch_arguments={
            'slam_params_file': LaunchConfiguration('slam_params_file'),
            'use_sim_time': LaunchConfiguration('use_sim_time'),
        }.items()
    )

    return LaunchDescription([
        params_file_arg,
        use_sim_time_arg,
        slam_toolbox,
    ])
