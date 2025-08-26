# Shadowsocks + v2ray-plugin Docker 服务

基于 Docker 的 Shadowsocks + v2ray-plugin 服务，使用 Nginx 作为流量入口点，支持动态用户管理。

## 特性

- 配置文件驱动的用户管理
- 动态添加/删除/启用/禁用用户
- 单容器多用户支持，每个用户使用独立端口
- 基于路径的用户路由
- 可配置的连接数和请求限制
- 健康检查
- 自动日志轮转和清理
- 优化的Docker镜像构建

## 快速开始

```bash
# 启动服务
./start.sh

# 查看用户列表
./manage_users.py list

# 添加用户
./manage_users.py add user2 mypassword --limit 10 --burst 20

# 重新加载服务
./manage_users.py reload

# 停止服务
./stop.sh
```

## 用户管理

### 查看用户
```bash
./manage_users.py list
```

### 添加用户
```bash
./manage_users.py add <用户ID> <密码> [--limit 连接数] [--burst 请求限制]
```

### 删除用户
```bash
./manage_users.py remove <用户ID>
```

### 禁用/启用用户
```bash
./manage_users.py disable <用户ID>
./manage_users.py enable <用户ID>
```

### 更新用户配置
```bash
./manage_users.py update <用户ID> [--password 新密码] [--limit 连接数] [--burst 请求限制]
```

### 重新加载服务
```bash
./manage_users.py reload
```

## 配置文件

### users.json
用户配置文件，包含所有用户信息和全局设置：

```json
{
  "users": [
    {
      "id": "superss",
      "password": "sssuper",
      "port": 10001,
      "path": "/ws/superss",
      "connection_limit": 2,
      "request_burst": 5,
      "enabled": true
    }
  ],
  "global": {
    "method": "aes-256-gcm",
    "timeout": 300,
    "fast_open": false,
    "reuse_port": true
  }
}
```

## 客户端配置

生成客户端配置文件：
```bash
python3 generate_client_configs.py <服务器IP>
```

配置文件将生成在 `client-configs/` 目录中。

## 监控

- 健康检查: `http://your-server-ip/health`
- 查看状态: `./status.sh`
- 查看日志: `docker-compose logs -f`

## 架构

- **Nginx**: 反向代理和流量入口
- **Shadowsocks**: 单容器多实例服务
- **v2ray-plugin**: WebSocket 插件
- **Python 脚本**: 配置生成和用户管理
- **Supervisor**: 进程管理

## 优化特性

1. **自动配置清理**: 删除用户时自动清理相关配置文件
2. **日志轮转**: 自动限制日志文件大小，防止磁盘空间耗尽
3. **镜像优化**: 使用多阶段构建和缓存优化，减少镜像大小
4. **错误处理**: 改进的错误处理和状态检查
5. **端口检查**: 启动前检查端口占用情况

## 优势

1. **动态管理**: 无需重启容器即可添加/删除用户
2. **配置驱动**: 所有配置集中在 users.json 中
3. **灵活控制**: 支持启用/禁用用户，不影响其他用户
4. **自动端口分配**: 自动分配可用端口
5. **批量操作**: 支持批量生成客户端配置
6. **资源管理**: 自动清理和日志轮转
