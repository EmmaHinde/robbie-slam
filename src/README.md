# robbie

A ROS 2 **Jazzy** package simulating a small **4-wheel-drive (skid-steer)** mobile
robot in **Gazebo Harmonic** (`gz sim`), with:

- 2D lidar → publishes `sensor_msgs/LaserScan` on `/scan`
- IMU → publishes `sensor_msgs/Imu` on `/imu`
- Wheel encoders (via the `DiffDrive` gz-sim plugin) → publishes
  `nav_msgs/Odometry` on `/odom` + `odom -> base_link` TF
- Drive control via standard `geometry_msgs/Twist` on `/cmd_vel`
- `sensor_msgs/JointState` on `/joint_states` + full TF tree via
  `robot_state_publisher`

Uses `ros_gz_sim` / `ros_gz_bridge` (not the classic `gazebo_ros` packages),
which is the supported combo for Jazzy + Harmonic.

## Requirements

```bash
sudo apt update
sudo apt install \
  ros-jazzy-ros-gz \
  ros-jazzy-xacro \
  ros-jazzy-robot-state-publisher \
  ros-jazzy-joint-state-publisher \
  ros-jazzy-joint-state-publisher-gui \
  ros-jazzy-teleop-twist-keyboard \
  ros-jazzy-rviz2
```

Make sure `GZ_VERSION=harmonic` (this is the default that `ros-jazzy-ros-gz`
pulls in).

## Build

Place this package in your workspace's `src/` folder, e.g.:

```bash
mkdir -p ~/ros2_ws/src
cp -r robbie ~/ros2_ws/src/
cd ~/ros2_ws
rosdep install --from-paths src --ignore-src -r -y
colcon build --packages-select robbie
source install/setup.bash
```

## Run the simulation

```bash
ros2 launch robbie gazebo.launch.py
```

This will:
1. Start `gz sim` with the included world (`worlds/empty_world.sdf`, a ground
   plane + two obstacle boxes) and the physics/sensors/IMU system plugins it needs.
2. Publish `robot_description` via `robot_state_publisher`.
3. Spawn the robot from `/robot_description` at the origin.
4. Start the `ros_gz_bridge` so `/cmd_vel`, `/odom`, `/tf`, `/scan`, `/imu`,
   `/joint_states` and `/clock` all show up as normal ROS 2 topics.

Add RViz2 alongside it:

```bash
ros2 launch robbie gazebo.launch.py rviz:=true
```

Useful launch arguments:

| Argument       | Default                          | Description                       |
|----------------|-----------------------------------|------------------------------------|
| `world`        | `worlds/empty_world.sdf`         | Path to the `.sdf` world to load   |
| `robot_name`   | `robbie`                   | Name of the spawned model          |
| `x`, `y`, `z`  | `0.0`, `0.0`, `0.08`              | Spawn pose                         |
| `use_sim_time` | `true`                            | Use `/clock` from Gazebo           |
| `rviz`         | `false`                           | Also launch RViz2                  |

To preview just the URDF/TF in RViz without Gazebo (sliders for each wheel):

```bash
ros2 launch robbie display.launch.py
```

## Driving the robot

**Keyboard teleop:**

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

**Command line:**

```bash
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist \
  "{linear: {x: 0.3}, angular: {z: 0.0}}" -r 10
```

**Included demo node** (drives in a repeating square):

```bash
ros2 run robbie demo_square.py
```

**Sensor sanity-check node** (prints odom/imu/scan summary while you drive):

```bash
ros2 run robbie demo_teleop_watch.py
```

## Topics published / subscribed

| Topic            | Type                          | Direction | Source                      |
|-------------------|-------------------------------|-----------|------------------------------|
| `/cmd_vel`        | `geometry_msgs/msg/Twist`     | sub       | DiffDrive gz plugin          |
| `/odom`           | `nav_msgs/msg/Odometry`       | pub       | DiffDrive gz plugin          |
| `/tf` (odom->base)| `tf2_msgs/msg/TFMessage`      | pub       | DiffDrive gz plugin          |
| `/scan`           | `sensor_msgs/msg/LaserScan`   | pub       | `gpu_lidar` sensor on lidar_link |
| `/imu`            | `sensor_msgs/msg/Imu`         | pub       | `imu` sensor on imu_link     |
| `/joint_states`   | `sensor_msgs/msg/JointState`  | pub       | JointStatePublisher gz plugin|
| `/clock`          | `rosgraph_msgs/msg/Clock`     | pub       | Gazebo sim clock             |

`robot_state_publisher` uses `/joint_states` + the URDF to publish the full
static/dynamic TF tree (`base_link -> *_wheel_link`, `base_link -> lidar_link`,
`base_link -> imu_link`).

## Package layout

```
robbie/
├── CMakeLists.txt
├── package.xml
├── urdf/
│   ├── robbie.urdf.xacro     # links, joints, inertias
│   ├── robbie.gazebo.xacro   # gz-sim plugins + lidar/imu sensors
│   └── materials.xacro             # RViz colors
├── worlds/
│   └── empty_world.sdf             # ground plane + 2 boxes + required plugins
├── launch/
│   ├── gazebo.launch.py            # full sim: gz sim + spawn + bridge (+ rviz)
│   └── display.launch.py           # RViz-only URDF preview
├── config/
│   └── bridge.yaml                 # ros_gz_bridge topic mappings
├── rviz/
│   └── robot.rviz
└── scripts/
    ├── demo_square.py              # drives a repeating square via /cmd_vel
    └── demo_teleop_watch.py        # prints live odom/imu/scan summary
```

## SLAM (slam_toolbox) and Navigation (Nav2)

Requires, additionally:

```bash
sudo apt install ros-jazzy-slam-toolbox ros-jazzy-navigation2 ros-jazzy-nav2-bringup
```

### 1. Build a map

```bash
ros2 launch robbie mapping_demo.launch.py
```

This brings up Gazebo, the robot, `slam_toolbox` (online-async mapping), and
RViz with a `Map` display. Drive the robot around to build up the map:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
# or: ros2 run robbie demo_square.py
```

Once you've covered the area you care about, save the map:

```bash
ros2 run nav2_map_server map_saver_cli -f ~/my_map
```

This writes `~/my_map.yaml` + `~/my_map.pgm`.

### 2. Navigate

**Option A — navigate while still mapping (no saved map needed):**

```bash
ros2 launch robbie nav_demo.launch.py
```

**Option B — navigate against the map you saved:**

```bash
ros2 launch robbie nav_demo.launch.py slam:=false map:=$HOME/my_map.yaml
```

In RViz:
- If using a saved map, click **2D Pose Estimate** and click-drag on the map
  at the robot's actual starting pose so `amcl` can localize.
- Click **2D Goal Pose**, click-drag anywhere reachable on the map, and Nav2
  will plan + drive the robot there, avoiding the obstacle boxes.

Or send a goal from the command line:

```bash
ros2 topic pub --once /goal_pose geometry_msgs/msg/PoseStamped \
  "{header: {frame_id: 'map'}, pose: {position: {x: 1.5, y: 0.5, z: 0.0}, orientation: {w: 1.0}}}"
```

### Launch files added for this

| File                       | What it does                                                          |
|-----------------------------|------------------------------------------------------------------------|
| `slam.launch.py`             | Just `slam_toolbox` (online-async). Run `gazebo.launch.py` separately. |
| `navigation.launch.py`       | Just the Nav2 stack (`nav2_bringup`) + Nav2's RViz view. `slam:=true/false`, `map:=<yaml>`. |
| `mapping_demo.launch.py`     | Gazebo + robot + `slam.launch.py` + RViz (map view) in one command.     |
| `nav_demo.launch.py`         | Gazebo + robot + `navigation.launch.py` in one command.                 |

`config/slam_toolbox_params.yaml` and `config/nav2_params.yaml` are tuned for
this robot's size and lidar range — in particular `robot_radius: 0.25`,
modest speed limits (`0.35 m/s` cruise), and `max_laser_range: 12.0` to match
the simulated lidar. If you change the robot's footprint or the lidar's
range in the xacro, update these to match.

### How the TF tree fits together

- `slam_toolbox` (mapping) or `amcl` (localization) publishes `map -> odom`
- the `DiffDrive` gz plugin publishes `odom -> base_link`
- `robot_state_publisher` publishes `base_link -> lidar_link`, `-> imu_link`,
  `-> *_wheel_link`

Nav2's costmaps consume `/scan` directly plus this TF tree — no extra sensor
fusion (e.g. `robot_localization`) is required for this setup, though adding
an EKF fusing `/imu` + `/odom` is a reasonable next step if wheel-slip makes
raw odometry noisy.

## Notes / things you may want to tune

- Robot dimensions/wheel separation/masses are defined as `xacro:property`
  values at the top of `urdf/robbie.urdf.xacro` — edit those to match
  your actual robot.
- The `DiffDrive` gz-sim plugin is used to drive all 4 wheels (2 left,
  2 right) as a skid-steer robot and simultaneously produces wheel-encoder-based
  odometry — there's no separate encoder plugin needed.
- If `/scan` or RViz show nothing, double check `ogre2` is available on your
  system (needed by `gz-sim-sensors-system` for the lidar).
- **Sensor frame_id quirk**: `gz-sim` stamps `/scan` and `/imu` messages with
  an auto-generated scoped `frame_id` (e.g. `robbie/base_link/lidar`)
  rather than the plain URDF link name (`lidar_link`) that
  `robot_state_publisher` uses in TF. `gazebo.launch.py` bridges this with two
  identity `static_transform_publisher` nodes (`lidar_frame_bridge`,
  `imu_frame_bridge`). If you rename the robot (`robot_name:=...`) or the
  lidar/imu sensor names in the xacro, these bridges use the `robot_name`
  launch argument automatically for the model part of the name, but if you
  change the *sensor* names (`lidar`, `imu_sensor` in
  `robbie.gazebo.xacro`) you'll need to update the `--child-frame-id`
  arguments in `gazebo.launch.py` to match. You can always confirm the exact
  string gz is using with `ros2 topic echo /scan --once | grep frame_id`.
