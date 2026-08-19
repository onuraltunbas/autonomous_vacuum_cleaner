import os
from glob import glob
from setuptools import setup

package_name = 'my_robot_vacuum'

# Klasörleri izole şekilde ROS2'ye tanıtıyoruz
data_files=[
    ('share/ament_index/resource_index/packages',
        ['resource/' + package_name]),
    ('share/' + package_name, ['package.xml']),
    # Launch dosyalarını kopyala
    (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*launch.[pxy][yma]*'))),
    # Worlds (Webots ortamları) klasörünü kopyala
    (os.path.join('share', package_name, 'worlds'), glob(os.path.join('worlds', '*.wbt'))),
    (os.path.join('share', package_name, 'resource'), glob(os.path.join('resource', '*.urdf'))),
]

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=data_files,
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='onur',
    maintainer_email='onur@todo.todo',
    description='Isolated Robot Vacuum Project',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            # Buraya daha sonra python kodlarımızın adını yazacağız
        ],
    },
)
