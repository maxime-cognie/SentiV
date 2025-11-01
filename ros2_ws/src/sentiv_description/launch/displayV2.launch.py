import os

from ament_index_python.packages import get_package_share_directory, get_package_prefix
from launch import LaunchDescription
from launch.actions import  IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

import xacro

def generate_launch_description():

    pkg_description_name = "sentiv_description"
    share_dir = get_package_share_directory(pkg_description_name)
    install_dir = get_package_prefix(pkg_description_name)

    robot_name = "SentiV"
    xacro_file = os.path.join(share_dir, 'xacro', 'sentiv.xacro')

    # convert XACRO file into URDF
    doc_robot = xacro.process_file(xacro_file, mappings={"r_n": xacro_file})  
    params_robot = {'use_sim_time': True, 'robot_description': doc_robot.toxml()}#, 'frame_prefix': '/' + robot_name + '/'}


    # Robot State Publisher
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        namespace=robot_name,
        executable='robot_state_publisher',
        output='screen',
        parameters=[params_robot]
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory('gazebo_ros'), 'launch'), '/gazebo.launch.py']),
        launch_arguments={"verbose": "false", 'pause': 'false'}.items()
    )

    spawn_entity = Node(package='gazebo_ros', 
                    namespace=robot_name,
                    executable='spawn_entity.py',
                    arguments=['-entity', robot_name, '-x', '1.0', '-y', '1.0', '-z', '0.2',
                                '-topic', '/' + robot_name + '/' + 'robot_description'],
                    output='screen')


    static_transform_publisher_node = Node(package='tf2_ros', 
                    executable='static_transform_publisher',
                    arguments=['--x', '0', '--y', '0', '--z', '0', '--yaw', '0', '--pitch', '0', '--roll', '0',
                    '--frame-id', '/world', '--child-frame-id', '/' + robot_name + '/odom'],
                    output='screen')
                    
    # RVIZ Configuration
    rviz_config_dir = os.path.join(get_package_share_directory(pkg_description_name), 'rviz', 'SentiV.rviz')

    rviz_node = Node(
            package='rviz2',
            executable='rviz2',
            output='screen',
            name='rviz_node',
            parameters=[{'use_sim_time': True}],
            arguments=['-d', rviz_config_dir])

    return LaunchDescription(
        [    
            robot_state_publisher_node,
            gazebo,
            spawn_entity,
            static_transform_publisher_node,
            rviz_node
        ]
    )
