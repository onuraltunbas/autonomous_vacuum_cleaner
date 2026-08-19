import os
import launch
from launch import LaunchDescription
from ament_index_python.packages import get_package_share_directory
from webots_ros2_driver.webots_launcher import WebotsLauncher
from webots_ros2_driver.webots_controller import WebotsController

def generate_launch_description():
    package_dir = get_package_share_directory('my_robot_vacuum')

    # 1. Webots simülatörünü başlat ve bizim odayı (room.wbt) aç
    webots = WebotsLauncher(
        world=os.path.join(package_dir, 'worlds', 'room.wbt')
    )

    with open(os.path.join(package_dir, 'resource', 'my_robot.urdf'), 'r') as infp:
        robot_desc = infp.read()

    # 2. Robotun beynini (ROS 2 Sürücüsünü) başlat ve URDF kimliğini tanıt
    robot_driver = WebotsController(
        robot_name='Create', # Webots'taki şasimizin tam adı
        parameters=[
            {'robot_description': robot_desc}
        ]
    )

    return LaunchDescription([
        webots,
        robot_driver,
        # Webots kapatıldığında ROS 2'yi de temizce ve güvenlice kapat
        launch.actions.RegisterEventHandler(
            event_handler=launch.event_handlers.OnProcessExit(
                target_action=webots,
                on_exit=[launch.actions.EmitEvent(event=launch.events.Shutdown())],
            )
        )
    ])

