#!/usr/bin/env python3
import json
import sys
import argparse
import subprocess
import os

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

def save_users_config(config):
    """保存用户配置文件"""
    with open('users.json', 'w') as f:
        json.dump(config, f, indent=2)

def find_next_port(users):
    """找到下一个可用端口"""
    used_ports = {user["port"] for user in users}
    port = 10001
    while port in used_ports:
        port += 1
    return port

def add_user(user_id, password, connection_limit=5, request_burst=10):
    """添加用户"""
    config = load_users_config()
    users = config["users"]
    
    # 检查用户是否已存在
    if any(user["id"] == user_id for user in users):
        print(f"错误: 用户 {user_id} 已存在")
        return False
    
    # 找到下一个可用端口
    port = find_next_port(users)
    
    # 创建新用户
    new_user = {
        "id": user_id,
        "password": password,
        "port": port,
        "path": f"/ws/{user_id}",
        "connection_limit": connection_limit,
        "request_burst": request_burst,
        "enabled": True
    }
    
    users.append(new_user)
    save_users_config(config)
    
    print(f"用户 {user_id} 添加成功:")
    print(f"  端口: {port}")
    print(f"  路径: /ws/{user_id}")
    print(f"  连接限制: {connection_limit}")
    print(f"  请求限制: {request_burst}")
    
    return True

def remove_user(user_id):
    """删除用户"""
    config = load_users_config()
    users = config["users"]
    
    # 查找用户
    user_index = None
    for i, user in enumerate(users):
        if user["id"] == user_id:
            user_index = i
            break
    
    if user_index is None:
        print(f"错误: 用户 {user_id} 不存在")
        return False
    
    # 删除用户
    removed_user = users.pop(user_index)
    save_users_config(config)
    
    print(f"用户 {user_id} 删除成功")
    return True

def disable_user(user_id):
    """禁用用户"""
    config = load_users_config()
    users = config["users"]
    
    for user in users:
        if user["id"] == user_id:
            user["enabled"] = False
            save_users_config(config)
            print(f"用户 {user_id} 已禁用")
            return True
    
    print(f"错误: 用户 {user_id} 不存在")
    return False

def enable_user(user_id):
    """启用用户"""
    config = load_users_config()
    users = config["users"]
    
    for user in users:
        if user["id"] == user_id:
            user["enabled"] = True
            save_users_config(config)
            print(f"用户 {user_id} 已启用")
            return True
    
    print(f"错误: 用户 {user_id} 不存在")
    return False

def list_users():
    """列出所有用户"""
    config = load_users_config()
    users = config["users"]
    
    print("用户列表:")
    print("-" * 80)
    print(f"{'ID':<10} {'端口':<6} {'路径':<15} {'连接限制':<8} {'状态':<6}")
    print("-" * 80)
    
    for user in users:
        status = "启用" if user["enabled"] else "禁用"
        print(f"{user['id']:<10} {user['port']:<6} {user['path']:<15} {user['connection_limit']:<8} {status:<6}")
    
    print("-" * 80)

def update_user(user_id, **kwargs):
    """更新用户配置"""
    config = load_users_config()
    users = config["users"]
    
    for user in users:
        if user["id"] == user_id:
            for key, value in kwargs.items():
                if key in user:
                    user[key] = value
                else:
                    print(f"警告: 未知配置项 {key}")
            
            save_users_config(config)
            print(f"用户 {user_id} 配置已更新")
            return True
    
    print(f"错误: 用户 {user_id} 不存在")
    return False

def reload_service():
    """重新加载服务"""
    print("重新生成配置文件...")
    try:
        # 重新生成配置
        subprocess.run(['docker-compose', 'exec', 'ss_v2ray', 'python3', '/usr/local/bin/generate_configs.py'], 
                      check=True, capture_output=True, text=True)
        
        # 重新加载supervisor
        subprocess.run(['docker-compose', 'exec', 'ss_v2ray', 'supervisorctl', 'reload'], 
                      check=True, capture_output=True, text=True)
        
        # 重新生成nginx配置
        subprocess.run(['python3', 'generate_nginx_config.py'], 
                      check=True, capture_output=True, text=True)
        
        # 重新加载nginx
        subprocess.run(['docker-compose', 'exec', 'nginx', 'nginx', '-s', 'reload'], 
                      check=True, capture_output=True, text=True)
        
        print("服务重新加载成功")
        return True
    except subprocess.CalledProcessError as e:
        print(f"重新加载失败: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description='Shadowsocks 用户管理工具')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 添加用户命令
    add_parser = subparsers.add_parser('add', help='添加用户')
    add_parser.add_argument('user_id', help='用户ID')
    add_parser.add_argument('password', help='密码')
    add_parser.add_argument('--limit', type=int, default=5, help='连接限制 (默认: 5)')
    add_parser.add_argument('--burst', type=int, default=10, help='请求限制 (默认: 10)')
    
    # 删除用户命令
    remove_parser = subparsers.add_parser('remove', help='删除用户')
    remove_parser.add_argument('user_id', help='用户ID')
    
    # 禁用用户命令
    disable_parser = subparsers.add_parser('disable', help='禁用用户')
    disable_parser.add_argument('user_id', help='用户ID')
    
    # 启用用户命令
    enable_parser = subparsers.add_parser('enable', help='启用用户')
    enable_parser.add_argument('user_id', help='用户ID')
    
    # 更新用户命令
    update_parser = subparsers.add_parser('update', help='更新用户配置')
    update_parser.add_argument('user_id', help='用户ID')
    update_parser.add_argument('--password', help='新密码')
    update_parser.add_argument('--limit', type=int, help='连接限制')
    update_parser.add_argument('--burst', type=int, help='请求限制')
    
    # 列出用户命令
    subparsers.add_parser('list', help='列出所有用户')
    
    # 重新加载命令
    subparsers.add_parser('reload', help='重新加载服务配置')
    
    args = parser.parse_args()
    
    if args.command == 'add':
        add_user(args.user_id, args.password, args.limit, args.burst)
        reload_service()
    elif args.command == 'remove':
        if remove_user(args.user_id):
            reload_service()
    elif args.command == 'disable':
        disable_user(args.user_id)
        reload_service()
    elif args.command == 'enable':
        enable_user(args.user_id)
        reload_service()
    elif args.command == 'update':
        if update_user(args.user_id, args.password, args.limit, args.burst):
            reload_service()
    elif args.command == 'list':
        list_users()
    elif args.command == 'reload':
        reload_service()
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
