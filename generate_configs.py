#!/usr/bin/env python3
import json
import os
import sys

def load_users_config():
    """加载用户配置文件"""
    try:
        with open('/config/users.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("错误: 找不到 users.json 配置文件")
        sys.exit(1)
    except json.JSONDecodeError:
        print("错误: users.json 格式不正确")
        sys.exit(1)

def generate_ss_config(user, global_config):
    """生成单个用户的 Shadowsocks 配置"""
    return {
        "server": "0.0.0.0",
        "server_port": user["port"],
        "password": user["password"],
        "method": global_config["method"],
        "plugin": "v2ray-plugin",
        "plugin_opts": f"server;path={user['path']};loglevel=none",
        "timeout": global_config["timeout"],
        "fast_open": global_config["fast_open"],
        "reuse_port": global_config["reuse_port"]
    }

def generate_supervisor_config(users):
    """生成 supervisor 配置"""
    config = """[supervisord]
nodaemon=true
user=root
logfile=/logs/supervisord.log
pidfile=/var/run/supervisord.pid

"""
    
    for user in users:
        if user["enabled"]:
            config += f"""[program:ss-{user['id']}]
command=ssserver -c /config/ss-{user['id']}.json
autostart=true
autorestart=true
stderr_logfile=/logs/ss-{user['id']}.err.log
stdout_logfile=/logs/ss-{user['id']}.out.log
stdout_logfile_maxbytes=10MB
stderr_logfile_maxbytes=10MB
stdout_logfile_backups=3
stderr_logfile_backups=3

"""
    
    return config

def cleanup_old_configs():
    """清理旧的配置文件"""
    config_dir = "/config"
    for filename in os.listdir(config_dir):
        if filename.startswith("ss-") and filename.endswith(".json"):
            filepath = os.path.join(config_dir, filename)
            try:
                os.remove(filepath)
                print(f"清理旧配置: {filename}")
            except OSError:
                pass

def main():
    """主函数"""
    # 加载配置
    config = load_users_config()
    users = config["users"]
    global_config = config["global"]
    
    # 过滤启用的用户
    enabled_users = [user for user in users if user["enabled"]]
    
    # 清理旧配置
    cleanup_old_configs()
    
    # 生成 Shadowsocks 配置文件
    for user in enabled_users:
        ss_config = generate_ss_config(user, global_config)
        config_path = f"/config/ss-{user['id']}.json"
        with open(config_path, 'w') as f:
            json.dump(ss_config, f, indent=2)
        print(f"生成配置文件: {config_path}")
    
    # 生成 supervisor 配置
    supervisor_config = generate_supervisor_config(enabled_users)
    with open('/etc/supervisor.d/supervisord.conf', 'w') as f:
        f.write(supervisor_config)
    print("生成 supervisor 配置")
    
    print(f"配置生成完成，共 {len(enabled_users)} 个用户")

if __name__ == "__main__":
    main()
