#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import UInt8
import sys, select

import tty, termios
  
msg = """
Control VIYA!
---------------------------
Moving around:
   q    w    e    r    u         o
   a    s    d         j    k    l
   z    x    c              m

q : stop all, brakes
e : stop rotation, no brakes
r : start publishing
s : stop all, no brakes
z : release brakes
c : stop publishing

lights control:

u : stop signals
o : all signals
j : left signal
k : headlights on
l : right signal
m : headlights off

CTRL-C to quit
"""



class ControlNode(Node):
    def __init__(self):
        super().__init__("control_node")
        
        self.publisher_ = self.create_publisher(Twist, "/cmd_vel", 10)
        self.publisher_controls = self.create_publisher(UInt8, "/controls", 10)

        # Hız limitleri
        self.max_linear = 5.0   # m/s
        self.min_linear = -5.0  # m/s
        self.max_angular = 1.0  # rad/s
        self.min_angular = -1.0 # rad/s
        
        self.settings = termios.tcgetattr(sys.stdin)

    def __encode(self, bit1_a, bit1_b, bit2):
        """
        bit1_a: 1 bitlik veri (0 veya 1)
        bit1_b: 1 bitlik veri (0 veya 1)
        bit2:   2 bitlik veri (0-3 arası)
        """
        # İlk 2 bit: bit1_a ve bit1_b
        result = (bit1_a & 0b1) << 7   # MSB
        result |= (bit1_b & 0b1) << 6  # ikinci bit
        
        # Sonraki 2 bit: bit2
        result |= (bit2 & 0b11) << 4   # üçüncü ve dördüncü bit
        
        # Kalan 4 bit boş (0)
        return result

    def getKey(self):
        tty.setraw(sys.stdin.fileno())
        rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
        if rlist:
            key = sys.stdin.read(1)
        else:
            key = ''
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
        return key

    def run(self):
        msg = Twist()
        controls = UInt8()
        publish_state = True
        brake = 0
        headlight = 0
        signals = 0

        try:
            while rclpy.ok():
                key = self.getKey()

                if key == "w":
                    msg.linear.x += 0.1
                elif key == "a":
                    msg.angular.z += 0.1
                elif key == "s":
                    msg.linear.x = 0.0
                    msg.angular.z = 0.0
                elif key == "d":
                    msg.angular.z -= 0.1
                elif key == "x":
                    msg.linear.x -= 0.1
                elif key == 'e':
                    msg.angular.z = 0.0
                elif key == 'q':
                    brake = 1         
                elif key == 'z':
                    brake = 0    
                elif key == 'c':
                    publish_state = False
                elif key == 'r':
                    publish_state = True
                elif key == 'k':
                    headlight = 1
                elif key == 'm':
                    headlight = 0
                elif key == 'j':
                    signals = 1
                elif key == 'l':
                    signals = 2
                elif key == 'o':
                    signals = 3
                elif key == 'u':
                    signals = 0
                else:
                    if key == "\x03":
                        break

                # Hız limitlerini uygula
                msg.linear.x = max(self.min_linear, min(self.max_linear, msg.linear.x))
                msg.angular.z = max(self.min_angular, min(self.max_angular, msg.angular.z))

                msg.angular.z = round(msg.angular.z, 3)
                msg.linear.x = round(msg.linear.x, 3)

                if publish_state:
                    controls.data = self.__encode(brake, headlight, signals)
                    self.publisher_.publish(msg)
                    self.publisher_controls.publish(controls)
        finally:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)


def main(args=None):
    print(msg)
    rclpy.init(args=args)
    node = ControlNode()
    try:
        node.run()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__=="__main__":
    main()
