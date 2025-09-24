#! /bin/bash
sudo cp 51-ant-plus.rules /etc/udev/rules.d/51-ant-plus.rules
sudo udevadm control --reload-rules
sudo udevadm trigger
