#!/usr/bin/env python3
"""
Bring up the 4WD robot in Gazebo Harmonic (gz sim), with:
  - robot_state_publisher (TF from the xacro description)
  - the robot spawned into the simulation
  - the ros_gz bridge (cmd_vel, odom, tf, scan, imu, joint_states, clock)

Example:
  ros2 launch robbie gazebo.launch.py
  ros2 launch robbie gazebo.launch.py world:=/path/to/other_world.sdf rviz:=true
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
import xacro


def generate_launch_description():
    pkg_share = get_package_share_directory('robbie')
    ros_gz_sim_share = get_package_share_directory('ros_gz_sim')

    default_world = os.path.join(pkg_share, 'worlds', 'empty_world.sdf')
    xacro_file = os.path.join(pkg_share, 'urdf', 'robbie.urdf.xacro')
    bridge_config = os.path.join(pkg_share, 'config', 'bridge.yaml')
    rviz_config = os.path.join(pkg_share, 'rviz', 'robot.rviz')

    # ---------------- Launch arguments ----------------
    world_arg = DeclareLaunchArgument(
        'world', default_value=default_world,
        description='Full path to the Gazebo (.sdf) world file'
    )
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time', default_value='true',
        description='Use simulation (Gazebo) clock'
    )
    robot_name_arg = DeclareLaunchArgument(
        'robot_name', default_value='robbie',
        description='Name of the robot model spawned in Gazebo'
    )
    x_arg = DeclareLaunchArgument('x', default_value='0.0')
    y_arg = DeclareLaunchArgument('y', default_value='0.0')
    z_arg = DeclareLaunchArgument('z', default_value='0.08')
    rviz_arg = DeclareLaunchArgument(
        'rviz', default_value='false',
        description='Launch RViz2 alongside the simulation'
    )

    world = LaunchConfiguration('world')
    use_sim_time = LaunchConfiguration('use_sim_time')
    robot_name = LaunchConfiguration('robot_name')
    x = LaunchConfiguration('x')
    y = LaunchConfiguration('y')
    z = LaunchConfiguration('z')
    rviz = LaunchConfiguration('rviz')

    # ---------------- Robot description (xacro -> URDF string) ----------------
    robot_description_config = xacro.process_file(xacro_file)
    robot_description = {'robot_description': robot_description_config.toxml()}

    # ---------------- Gazebo Harmonic (gz sim) ----------------
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_sim_share, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': [world, ' -r']}.items()
    )

    # ---------------- robot_state_publisher ----------------
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[robot_description, {'use_sim_time': use_sim_time}],
    )

    # ---------------- Spawn robot into Gazebo ----------------
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        name='spawn_robbie',
        output='screen',
        arguments=[
            '-topic', 'robot_description',
            '-name', robot_name,
            '-x', x, '-y', y, '-z', z,
        ],
    )

    # ---------------- ROS <-> Gazebo bridge ----------------
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='ros_gz_bridge',
        output='screen',
        parameters=[
            {'config_file': bridge_config},
            {'use_sim_time': use_sim_time},
        ],
    )

    # ---------------- Optional RViz ----------------
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config],
        parameters=[{'use_sim_time': use_sim_time}],
        condition=IfCondition(rviz),
    )

    # ---------------- Bridge Gazebo's scoped sensor frame_ids ----------------
    # gz-sim's sensor systems stamp LaserScan/Imu messages with an
    # auto-generated frame_id of the form "<model_name>/<link_name>/<sensor_name>"
    # (e.g. "robbie/base_link/lidar"), ignoring the plain URDF link name.
    # robot_state_publisher only ever publishes TF using the URDF's own link
    # names ("lidar_link", "imu_link"), so without this the two frame trees
    # never connect and slam_toolbox/nav2/rviz can't transform the scan/imu data.
    # Both sensors are mounted with zero relative offset, so an identity
    # static transform correctly bridges the two names for the same physical frame.
    lidar_frame_bridge = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='lidar_frame_bridge',
        output='screen',
        arguments=[
            '--x', '0', '--y', '0', '--z', '0',
            '--roll', '0', '--pitch', '0', '--yaw', '0',
            '--frame-id', 'lidar_link',
            '--child-frame-id', [robot_name, '/base_link/lidar'],
        ],
    )

    imu_frame_bridge = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='imu_frame_bridge',
        output='screen',
        arguments=[
            '--x', '0', '--y', '0', '--z', '0',
            '--roll', '0', '--pitch', '0', '--yaw', '0',
            '--frame-id', 'imu_link',
            '--child-frame-id', [robot_name, '/base_link/imu_sensor'],
        ],
    )

    return LaunchDescription([
        world_arg,
        use_sim_time_arg,
        robot_name_arg,
        x_arg, y_arg, z_arg,
        rviz_arg,
        gz_sim,
        robot_state_publisher,
        spawn_robot,
        bridge,
        lidar_frame_bridge,
        imu_frame_bridge,
        rviz_node,
    ])
