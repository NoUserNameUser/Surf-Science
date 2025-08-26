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

def generate_nginx_config(users):
    """生成 Nginx 配置"""
    # 生成 upstream 配置
    upstream_config = ""
    for user in users:
        if user["enabled"]:
            upstream_config += f"upstream ss_{user['id']} {{ server ss_v2ray:{user['port']}; }}\n"
    
    # 生成 location 配置
    location_config = ""
    for user in users:
        if user["enabled"]:
            location_config += f"""
    # {user['id']} 路由 - 限制{user['connection_limit']}个连接
    location {user['path']} {{
        limit_conn conn_limit_per_ip {user['connection_limit']};
        limit_req zone=req_limit_per_ip burst={user['request_burst']} nodelay;
        proxy_pass http://ss_{user['id']};
        include /etc/nginx/conf.d/proxy.conf;
    }}"""
    
    return upstream_config, location_config

def main():
    """主函数"""
    # 加载配置
    config = load_users_config()
    users = config["users"]
    
    # 过滤启用的用户
    enabled_users = [user for user in users if user["enabled"]]
    
    # 生成 Nginx 配置
    upstream_config, location_config = generate_nginx_config(enabled_users)
    
    nginx_config = f"""# 上游服务器配置
{upstream_config}
server {{
    listen 80;
    server_name _;
{location_config}

    # 健康检查
    location /health {{
        access_log off;
        return 200 "healthy\\n";
        add_header Content-Type text/plain;
    }}

    # 默认页面
    location / {{ return 404; }}
}}
"""
    
    # 确保目录存在
    os.makedirs('nginx/conf.d', exist_ok=True)
    
    # 写入配置文件
    with open('nginx/conf.d/default.conf', 'w') as f:
        f.write(nginx_config)
    
    print("生成 Nginx 配置: nginx/conf.d/default.conf")
    print(f"配置生成完成，共 {len(enabled_users)} 个用户")

if __name__ == "__main__":
    main()
