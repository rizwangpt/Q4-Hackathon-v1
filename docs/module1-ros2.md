# ROS 2 Basics

## Learning Objectives
- Understand ROS 2 architecture and core concepts
- Learn how nodes communicate via topics
- Create robot models using URDF

## Core Concepts

**ROS 2 (Robot Operating System 2)** is a middleware framework for robot software development. It provides a distributed communication layer that enables robot components to exchange data in real-time.

**Nodes** are independent processes that perform specific tasks. Each node runs a single computational purpose (e.g., sensor processing, motor control, path planning). Nodes communicate without direct dependencies, enabling modular robot architectures.

**Topics** are named channels for asynchronous message passing. Publishers send messages to topics, and subscribers receive them. The publish-subscribe pattern decouples senders from receivers. Example: A camera node publishes images to `/camera/raw`, while a vision node subscribes to process them.

**URDF (Unified Robot Description Format)** is an XML format for describing robot physical structure. It defines links (rigid bodies), joints (connections), visual geometry, and collision meshes. URDF files enable simulation and motion planning by providing a complete kinematic model.

## Practical Example

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class MinimalPublisher(Node):
    def __init__(self):
        super().__init__('minimal_publisher')
        self.publisher = self.create_publisher(String, 'topic', 10)
        self.timer = self.create_timer(1.0, self.timer_callback)

    def timer_callback(self):
        msg = String()
        msg.data = 'Hello ROS 2'
        self.publisher.publish(msg)

def main():
    rclpy.init()
    node = MinimalPublisher()
    rclpy.spin(node)
```

This creates a ROS 2 node that publishes "Hello ROS 2" every second to a topic.

## Quick Exercise

1. Install ROS 2 Humble: Follow [official installation guide](https://docs.ros.org/en/humble/Installation.html)
2. Create a subscriber node that listens to the publisher above and prints received messages

## Further Resources

- [ROS 2 Documentation](https://docs.ros.org/en/humble/)
- [ROS 2 Tutorials](https://docs.ros.org/en/humble/Tutorials.html)
- [URDF Tutorials](http://wiki.ros.org/urdf/Tutorials)
- [ROS 2 Design Decisions](https://design.ros2.org/)
- [Awesome ROS 2 Projects](https://github.com/fkromer/awesome-ros2)
