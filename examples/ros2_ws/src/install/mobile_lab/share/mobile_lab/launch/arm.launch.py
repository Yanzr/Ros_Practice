from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    config = Path(get_package_share_directory('mobile_lab')) / 'config'
    return LaunchDescription([
        DeclareLaunchArgument('rviz', default_value='true'),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': (config / 'arm.urdf').read_text()}]),
        Node(package='mobile_lab', executable='arm', output='screen'),
        Node(package='rviz2', executable='rviz2', arguments=['-d', str(config / 'arm.rviz')],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
