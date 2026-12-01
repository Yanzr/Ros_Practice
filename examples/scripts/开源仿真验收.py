#!/usr/bin/env python3
"""Run an isolated upstream integration exercise; prints measured acceptance results."""
import argparse
from contextlib import ExitStack
import math
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time

parser = argparse.ArgumentParser()
parser.add_argument('case', choices=['gazebo', 'nav2'])
args = parser.parse_args()
os.environ.setdefault('ROS_DOMAIN_ID', '87' if args.case == 'gazebo' else '88')
os.environ.setdefault('GAZEBO_MASTER_URI', 'http://127.0.0.1:11487')

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan
from rclpy.qos import qos_profile_sensor_data

logs = Path(tempfile.mkdtemp(prefix='ros-class-'))
print('Logs:', logs, flush=True)


def close_process(process):
    if process.poll() is None:
        for sig, grace in [(signal.SIGINT, 12), (signal.SIGTERM, 3), (signal.SIGKILL, 2)]:
            try:
                os.killpg(process.pid, sig)
                process.wait(timeout=grace)
                break
            except ProcessLookupError:
                break
            except subprocess.TimeoutExpired:
                continue


with ExitStack() as stack:
    def launch(name, *options):
        log = stack.enter_context((logs / (name + '.log')).open('w'))
        proc = subprocess.Popen(['ros2', 'launch', 'mobile_lab', name + '.launch.py', *options],
                                stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        stack.callback(close_process, proc)

    rclpy.init()
    stack.callback(rclpy.try_shutdown)
    node = rclpy.create_node('integration_check')
    stack.callback(node.destroy_node)
    observed = {}
    def wait(predicate, timeout, description):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.1)
            if predicate():
                return
        raise TimeoutError(description)

    node.create_subscription(Odometry, '/odom', lambda msg: observed.update(odom=msg), qos_profile_sensor_data)
    node.create_subscription(LaserScan, '/scan', lambda msg: observed.update(scan=msg), qos_profile_sensor_data)

    if args.case == 'gazebo':
        launch('burger', 'gui:=false')
        wait(lambda: 'odom' in observed and 'scan' in observed, 75, 'No odom or scan from Gazebo')
        first = observed['odom'].pose.pose.position
        command = node.create_publisher(Twist, '/cmd_vel', 5)
        v = Twist()
        v.linear.x = 0.12
        def moved():
            command.publish(v)
            pos = observed['odom'].pose.pose.position
            return math.hypot(pos.x - first.x, pos.y - first.y) >= 0.12
        try:
            wait(moved, 35, 'Less than 0.12 m travelled')
        finally:
            command.publish(Twist())
        pos = observed['odom'].pose.pose.position
        print(f'Gazebo: travelled {math.hypot(pos.x-first.x, pos.y-first.y):.3f} m; '
              f"scan rays={len(observed['scan'].ranges)}")
    else:
        from action_msgs.msg import GoalStatus
        from geometry_msgs.msg import PoseWithCovarianceStamped
        from nav2_msgs.action import NavigateToPose
        from rclpy.action import ActionClient
        launch('room', 'rviz:=false')
        mapfile = Path(__file__).resolve().parents[1] / 'data' / '仿真样例地图' / 'room.yaml'
        launch('navigation', 'map:=' + str(mapfile))
        node.create_subscription(PoseWithCovarianceStamped, '/amcl_pose',
                                 lambda msg: observed.update(pose=msg), qos_profile_sensor_data)
        initial_pub = node.create_publisher(PoseWithCovarianceStamped, '/initialpose', 10)
        initial = PoseWithCovarianceStamped()
        initial.header.frame_id = 'map'
        initial.pose.pose.orientation.w = 1.
        initial.pose.covariance[0] = initial.pose.covariance[7] = 0.01
        initial.pose.covariance[35] = 0.01
        next_pose = [0.]
        def localized():
            now = time.monotonic()
            if 'pose' not in observed and now >= next_pose[0]:
                initial.header.stamp = node.get_clock().now().to_msg()
                initial_pub.publish(initial)
                next_pose[0] = now + 2
            return 'pose' in observed
        wait(localized, 60, 'AMCL pose missing')
        client = ActionClient(node, NavigateToPose, '/navigate_to_pose')
        wait(client.server_is_ready, 50, 'Navigator not ready')
        from lifecycle_msgs.srv import GetState
        state = node.create_client(GetState, '/bt_navigator/get_state')
        wait(state.service_is_ready, 45, 'Navigator lifecycle service missing')
        deadline = time.monotonic() + 45
        while time.monotonic() < deadline:
            reply = state.call_async(GetState.Request())
            wait(reply.done, 5, 'Navigator state query timed out')
            if reply.result().current_state.label == 'active':
                break
            time.sleep(0.25)
        else:
            raise TimeoutError('Navigator did not activate')
        goal = NavigateToPose.Goal()
        goal.pose.header.frame_id = 'map'
        goal.pose.header.stamp = node.get_clock().now().to_msg()
        goal.pose.pose.position.x = 1.0
        goal.pose.pose.position.y = 0.5
        goal.pose.pose.orientation.w = 1.
        sent = client.send_goal_async(goal)
        wait(sent.done, 10, 'No goal acknowledgement')
        handle = sent.result()
        if not handle.accepted:
            raise RuntimeError('Goal rejected')
        result = handle.get_result_async()
        wait(result.done, 90, 'Navigation timed out')
        status = result.result().status
        if status != GoalStatus.STATUS_SUCCEEDED:
            raise RuntimeError(f'Nav2 goal ended with status {status}')
        pos = observed['odom'].pose.pose.position
        print(f'Nav2 goal succeeded, final odometry ({pos.x:.3f}, {pos.y:.3f})')

