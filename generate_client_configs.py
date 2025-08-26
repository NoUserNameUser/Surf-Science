#!/usr/bin/env python3
import json
import os
import sys

def load_users_config():
    """加载用户配置文件"""
    try:
        with open('users.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("错误: 找不到 users.json 配置文件")
        sys.exit(1)
    except json.JSONDecodeError:
        print("错误: users.json 格式不正确")
        sys.exit(1)

def generate_client_config(user, server_ip):
    """生成客户端配置"""
    return {
        "server": server_ip,
        "server_port": 80,
        "password": user["password"],
        "method": "aes-256-gcm",
        "plugin": "v2ray-plugin",
        "plugin_opts": f"client;path={user['path']};loglevel=none",
        "timeout": 300,
        "fast_open": False
    }

def main():
    if len(sys.argv) != 2:
        print("用法: python3 generate_client_configs.py <服务器IP>")
        sys.exit(1)
    
    server_ip = sys.argv[1]
    config = load_users_config()
    users = config["users"]
    
    # 创建客户端配置目录
    os.makedirs("client-configs", exist_ok=True)
    
    # 为每个启用的用户生成配置文件
    for user in users:
        if user["enabled"]:
            client_config = generate_client_config(user, server_ip)
            config_path = f"client-configs/{user['id']}.json"
            
            with open(config_path, 'w') as f:
                json.dump(client_config, f, indent=2)
            
            print(f"生成客户端配置: {config_path}")
    
    print(f"客户端配置生成完成，共 {len([u for u in users if u['enabled']])} 个用户")

if __name__ == "__main__":
    main()
