#!/bin/bash

# 创建日志目录
mkdir -p /logs

# 生成配置文件
python3 /usr/local/bin/generate_configs.py

# 启动 supervisor
exec /usr/bin/supervisord -c /etc/supervisor.d/supervisord.conf
