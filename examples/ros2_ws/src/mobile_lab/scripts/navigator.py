#!/usr/bin/env python3
"""Plan on a frozen occupancy grid and follow cell centres in map coordinates."""
from collections import deque
import math

from geometry_msgs.msg import PoseStamped, Twist
from nav_msgs.msg import OccupancyGrid, Path
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile
from rclpy.time import Time
from tf2_ros import Buffer, TransformException, TransformListener


def shortest_path(grid, start, goal, radius):
    width, height = grid.info.width, grid.info.height
    margin = math.ceil(radius / grid.info.resolution)
    offsets = [(dx, dy) for dx in range(-margin, margin + 1)
               for dy in range(-margin, margin + 1) if dx*dx + dy*dy <= margin*margin]
    def safe(cell):
        for dx, dy in offsets:
            x, y = cell[0] + dx, cell[1] + dy
            if not (0 <= x < width and 0 <= y < height and grid.data[y*width+x] == 0):
                return False
        return True
    if not safe(start) or not safe(goal):
        return []
    parents = {start: None}
    queue = deque([start])
    checked = {start}
    while queue:
        current = queue.popleft()
        if current == goal:
            path = []
            while current is not None:
                path.append(current)
                current = parents[current]
            return path[::-1]
        for dx, dy in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            neighbor = current[0]+dx, current[1]+dy
            if neighbor in checked:
                continue
            checked.add(neighbor)
            if safe(neighbor):
                parents[neighbor] = current
                queue.append(neighbor)
    return []


class Navigator(Node):
    def __init__(self):
        super().__init__('grid_navigator')
        self.goal = (self.declare_parameter('goal_x', 1.0).value,
                     self.declare_parameter('goal_y', 0.5).value)
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.grid = None
        self.route = None
        self.done = False
        self.create_subscription(OccupancyGrid, '/map', self.set_map, qos)
        self.path_pub = self.create_publisher(Path, '/plan', qos)
        self.cmd = self.create_publisher(Twist, '/cmd_vel', 10)
        self.create_timer(0.1, self.step)

    def set_map(self, grid):
        self.grid = grid

    def step(self):
        if self.done or self.grid is None:
            return
        try:
            tf = self.buffer.lookup_transform('map', 'base_link', Time()).transform
        except TransformException:
            self.cmd.publish(Twist())
            return
        x, y = tf.translation.x, tf.translation.y
        angle = 2 * math.atan2(tf.rotation.z, tf.rotation.w)
        if self.route is None:
            info = self.grid.info
            origin = info.origin.position
            scale = info.resolution
            def cell(px, py):
                return math.floor((px-origin.x)/scale), math.floor((py-origin.y)/scale)
            cells = shortest_path(self.grid, cell(x, y), cell(*self.goal), 0.32)
            if not cells:
                self.get_logger().error('Goal unreachable or inside clearance margin')
                self.done = True
                return
            self.route = deque((origin.x+(i+0.5)*scale, origin.y+(j+0.5)*scale) for i, j in cells)
            path = Path()
            path.header.frame_id = 'map'
            path.header.stamp = self.get_clock().now().to_msg()
            for px, py in self.route:
                pose = PoseStamped()
                pose.header = path.header
                pose.pose.position.x, pose.pose.position.y = px, py
                pose.pose.orientation.w = 1.
                path.poses.append(pose)
            self.path_pub.publish(path)
            self.get_logger().info(f'Planned {len(cells)} cells')
        while self.route and math.dist((x, y), self.route[0]) < 0.08:
            self.route.popleft()
        velocity = Twist()
        if self.route:
            px, py = self.route[0]
            err = math.atan2(py-y, px-x) - angle
            err = math.atan2(math.sin(err), math.cos(err))
            velocity.angular.z = max(-1.8, min(1.8, 3*err))
            velocity.linear.x = 0.3 * max(0., math.cos(err))
        else:
            self.get_logger().info('Goal reached')
            self.done = True
        self.cmd.publish(velocity)


def main():
    rclpy.init()
    node = Navigator()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
