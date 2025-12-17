# Digital Twins

## Learning Objectives
- Understand digital twin concepts for robotics
- Simulate physical robots using Gazebo
- Model sensors like LiDAR for testing

## Core Concepts

**Digital Twin** is a virtual replica of a physical robot that mirrors its behavior, sensors, and environment in real-time. It enables testing, validation, and debugging without physical hardware. Digital twins reduce development costs and accelerate iteration cycles.

**Gazebo** is an open-source 3D robot simulator with realistic physics engines. It simulates gravity, friction, collisions, and sensor noise. Gazebo integrates with ROS 2, allowing nodes to interact with simulated robots using the same interfaces as real hardware.

**Physics Simulation** uses engines like ODE or Bullet to compute forces, torques, and motion. Parameters include mass, inertia, friction coefficients, and damping. Accurate physics ensure that simulated behavior predicts real-world performance.

**LiDAR (Light Detection and Ranging)** sensors emit laser pulses and measure return times to create 3D point clouds. In Gazebo, LiDAR is simulated with configurable range, resolution, and noise. LiDAR data is published to ROS 2 topics for perception algorithms like SLAM and obstacle detection.

## Practical Example

```xml
<!-- Gazebo LiDAR sensor definition -->
<gazebo reference="lidar_link">
  <sensor type="ray" name="lidar_sensor">
    <pose>0 0 0 0 0 0</pose>
    <update_rate>10</update_rate>
    <ray>
      <scan>
        <horizontal>
          <samples>360</samples>
          <resolution>1</resolution>
          <min_angle>-3.14159</min_angle>
          <max_angle>3.14159</max_angle>
        </horizontal>
      </scan>
      <range>
        <min>0.1</min>
        <max>10.0</max>
      </range>
    </ray>
    <plugin name="gazebo_ros_lidar" filename="libgazebo_ros_ray_sensor.so">
      <ros>
        <namespace>/robot</namespace>
        <remapping>~/out:=scan</remapping>
      </ros>
      <output_type>sensor_msgs/LaserScan</output_type>
    </plugin>
  </sensor>
</gazebo>
```

This defines a 360-degree LiDAR with 10m range, publishing scan data to `/robot/scan`.

## Quick Exercise

1. Install Gazebo: `sudo apt install gazebo ros-humble-gazebo-ros-pkgs`
2. Launch a sample world and visualize LiDAR data in RViz

## Further Resources

- [Gazebo Documentation](https://gazebosim.org/docs)
- [ROS 2 Gazebo Integration](https://github.com/ros-simulation/gazebo_ros_pkgs)
- [Digital Twin Concepts](https://www.ibm.com/topics/what-is-a-digital-twin)
- [LiDAR Sensor Guide](https://www.slamtec.com/en/Lidar)
- [Physics Engines Comparison](https://gazebosim.org/api/physics/7/physicsengineplugin.html)
