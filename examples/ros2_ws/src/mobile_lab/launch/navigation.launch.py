"""Start Nav2 on a saved map, alongside an already running simulator."""
from pathlib import Path
from tempfile import TemporaryDirectory
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from nav2_common.launch import RewrittenYaml


def generate_launch_description():
    nav = Path(get_package_share_directory('nav2_bringup'))
    params = RewrittenYaml(
        source_file=str(nav / 'params' / 'nav2_params.yaml'),
        param_rewrites={'base_frame_id': 'base_link', 'set_initial_pose': 'true'},
        convert_types=True)
    alias = TemporaryDirectory(prefix='mobile-map-')
    def start(context):
        original = Path(LaunchConfiguration('map').perform(context)).resolve(strict=True)
        # Preserve relative image paths beside the YAML through the directory alias.
        folder = Path(alias.name) / 'maps'
        folder.symlink_to(original.parent, target_is_directory=True)
        return [IncludeLaunchDescription(PythonLaunchDescriptionSource(str(nav / 'launch' / 'bringup_launch.py')),
            launch_arguments={'map': str(folder / original.name),
                              'use_sim_time': LaunchConfiguration('use_sim_time'),
                              'use_composition': 'False', 'params_file': params}.items())]
    return LaunchDescription([
        DeclareLaunchArgument('map', description='Absolute path to saved map YAML'),
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        OpaqueFunction(function=start),
    ])
