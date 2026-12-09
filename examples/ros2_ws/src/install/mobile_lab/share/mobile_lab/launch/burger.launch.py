"""Offline practice world with ROBOTIS Burger and the Gazebo ROS plugins."""
from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    lab = Path(get_package_share_directory('mobile_lab'))
    tb = Path(get_package_share_directory('turtlebot3_gazebo')) / 'launch'
    gz = Path(get_package_share_directory('gazebo_ros')) / 'launch'

    def include(path, **kwargs):
        return IncludeLaunchDescription(PythonLaunchDescriptionSource(str(path)),
                                        launch_arguments=kwargs.items())

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        SetEnvironmentVariable('TURTLEBOT3_MODEL', 'burger'),
        SetEnvironmentVariable('GAZEBO_MODEL_DATABASE_URI', ''),
        include(gz / 'gzserver.launch.py', world=str(lab / 'config' / 'room.world')),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(gz / 'gzclient.launch.py')),
                                 condition=IfCondition(LaunchConfiguration('gui'))),
        include(tb / 'robot_state_publisher.launch.py', use_sim_time='true'),
        include(tb / 'spawn_turtlebot3.launch.py', x_pose='0.0', y_pose='0.0'),
    ])
