 

| Topic            | Type                          | Direction | Source                      |
|-------------------|-------------------------------|-----------|------------------------------|
| `/cmd_vel`        | `geometry_msgs/msg/Twist`     | sub       | DiffDrive gz plugin          |
| `/odom`           | `nav_msgs/msg/Odometry`       | pub       | DiffDrive gz plugin          |
| `/tf` (odom->base)| `tf2_msgs/msg/TFMessage`      | pub       | DiffDrive gz plugin          |
| `/scan`           | `sensor_msgs/msg/LaserScan`   | pub       | `gpu_lidar` sensor on lidar_link |
| `/imu`            | `sensor_msgs/msg/Imu`         | pub       | `imu` sensor on imu_link     |
| `/joint_states`   | `sensor_msgs/msg/JointState`  | pub       | JointStatePublisher gz plugin|
| `/clock`          | `rosgraph_msgs/msg/Clock`     | pub       | Gazebo sim clock             |


