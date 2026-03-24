# 1.环境安装

```
sudo apt-get update
sudo apt install lm-sensors  python3-pip tmux smartmontools -y
conda create -n py38 python=3.8
pip3 install -r requirements.txt
```

# 2.运行命令
```
# `time_interval`为读取频率，单位是s
sudo python3  run.py  --time_interval 5   --monitor_dir ./
# `log_name`支持自定义log名称，可选参数
sudo python3  run.py --time_interval 5   --monitor_dir ./  --log_name test
```

## 3.展示页面

```
sudo python3 show.py -n 20260115
```

