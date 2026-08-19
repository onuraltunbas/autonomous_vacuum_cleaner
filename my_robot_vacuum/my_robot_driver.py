import rclpy
from geometry_msgs.msg import Twist

class MyRobotDriver:
    def init(self, webots_node, properties):
        self.__robot = webots_node.robot

        self.__left_motor = self.__robot.getDevice('left wheel motor')
        self.__right_motor = self.__robot.getDevice('right wheel motor')
        
        self.__left_motor.setPosition(float('inf'))
        self.__left_motor.setVelocity(0.0)
        self.__right_motor.setPosition(float('inf'))
        self.__right_motor.setVelocity(0.0)
        
        self.__target_twist = Twist()

        # ROS 2 zaten başlatılmadıysa güvenli bir şekilde başlatıyoruz
        if not rclpy.ok():
            rclpy.init(args=None)
            
        self.__node = rclpy.create_node('my_robot_driver_node')
        self.__node.create_subscription(Twist, 'cmd_vel', self.__cmd_vel_callback, 1)

    def __cmd_vel_callback(self, twist):
        self.__target_twist = twist

    def step(self):
        rclpy.spin_once(self.__node, timeout_sec=0)
        
        forward_speed = self.__target_twist.linear.x
        turn_speed = self.__target_twist.angular.z
        
        left_speed = (forward_speed - turn_speed) * 10.0
        right_speed = (forward_speed + turn_speed) * 10.0
        
        self.__left_motor.setVelocity(left_speed)
        self.__right_motor.setVelocity(right_speed)
