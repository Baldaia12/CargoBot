from math import radians
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def include(package, filename, **arguments):
    path = Path(get_package_share_directory(package)) / 'launch' / filename
    return GroupAction([IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(path)), launch_arguments=arguments.items()
    )])


def generate_launch_description():
    share = Path(get_package_share_directory('trc_mapping'))
    config = share / 'config'
    default_map = str(share / 'maps' / 'mapa1final.yaml')

    x_arg = DeclareLaunchArgument('x', default_value='7.2')
    y_arg = DeclareLaunchArgument('y', default_value='8.9')
    yaw_arg = DeclareLaunchArgument('yaw', default_value=str(radians(0.7)))
    map_arg = DeclareLaunchArgument('map', default_value=default_map)

    map_yaml = LaunchConfiguration('map')
    params = [str(config / 'nav2.yaml'), {'use_sim_time': True}]

    # 1. Simulação Gazebo + Spawn do CargoBot (igual ao manual.launch.py)
    gazebo = include('simul_worlds', 'gazebo.launch.py', world='building')
    robot = include(
        'turtlebot4_gz_bringup', 'turtlebot4_spawn.launch.py',
        world='building',
        x=LaunchConfiguration('x'),
        y=LaunchConfiguration('y'),
        z='0.0',
        yaw=LaunchConfiguration('yaw'),
        use_sim_time='true',
        rviz='false',
        slam='false',
        localization='false',
        nav2='false',
    )

    # 2. Localização (Map Server + AMCL)
    map_server = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        output='screen',
        parameters=[*params, {'yaml_filename': map_yaml}],
        remappings=[('/tf', 'tf'), ('/tf_static', 'tf_static')],
    )
    amcl = Node(
        package='nav2_amcl',
        executable='amcl',
        name='amcl',
        output='screen',
        parameters=params,
        remappings=[('/tf', 'tf'), ('/tf_static', 'tf_static')],
    )
    loc_manager = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_localization',
        output='screen',
        parameters=[{
            'use_sim_time': True,
            'autostart': True, 'bond_timeout': 0.0,
            'node_names': ['map_server', 'amcl'],
        }],
    )

    # 3. Navegação Nav2 (mantendo o pipeline velocity_smoother -> collision_monitor)
    servers = [
        ('nav2_controller', 'controller_server'),
        ('nav2_planner', 'planner_server'),
        ('nav2_smoother', 'smoother_server'),
        ('nav2_behaviors', 'behavior_server'),
        ('nav2_bt_navigator', 'bt_navigator'),
        ('nav2_velocity_smoother', 'velocity_smoother'),
        ('nav2_collision_monitor', 'collision_monitor'),
    ]
    nav_nodes = []
    for package, executable in servers:
        remaps = [('/tf', 'tf'), ('/tf_static', 'tf_static')]
        if executable in ('controller_server', 'behavior_server', 'velocity_smoother'):
            remaps.append(('cmd_vel', 'cmd_vel_nav'))
        nav_nodes.append(Node(
            package=package,
            executable=executable,
            name=executable,
            parameters=params,
            remappings=remaps,
            output='screen',
        ))

    nav_manager = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_navigation',
        output='screen',
        parameters=[{
            'use_sim_time': True,
            'autostart': True, 'bond_timeout': 0.0,
            'node_names': [name for _, name in servers],
        }],
    )

    # 4. Visualização RViz
    viewer = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        parameters=[{'use_sim_time': True}],
        arguments=['-d', str(config / 'mapping.rviz')],
    )

    return LaunchDescription([
        x_arg, y_arg, yaw_arg, map_arg,
        gazebo, robot,
        map_server, amcl, loc_manager,
        *nav_nodes, nav_manager,
        viewer,
    ])
