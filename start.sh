#!/bin/bash

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${GREEN}启动 Shadowsocks + v2ray-plugin 服务...${NC}"

# 创建目录
mkdir -p logs/nginx config client-configs

# 检查依赖
for cmd in docker docker-compose python3; do
    if ! command -v $cmd &> /dev/null; then
        echo -e "${RED}错误: $cmd 未安装${NC}"
        exit 1
    fi
done

# 检查配置文件
if [ ! -f "users.json" ]; then
    echo -e "${YELLOW}创建默认用户配置文件...${NC}"
    cp users.json.example users.json 2>/dev/null || echo "请手动创建 users.json 文件"
fi

# 检查端口占用
if lsof -Pi :80 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo -e "${YELLOW}警告: 端口80已被占用${NC}"
fi

# 构建并启动
echo -e "${YELLOW}构建并启动服务...${NC}"
docker-compose up -d --build

# 等待服务启动
echo -e "${BLUE}等待服务启动...${NC}"
sleep 5

# 检查服务状态
if docker-compose ps | grep -q "Up"; then
    echo -e "${GREEN}服务启动成功！${NC}"
else
    echo -e "${RED}服务启动失败，请检查日志${NC}"
    docker-compose logs --tail=10
    exit 1
fi

# 显示状态
docker-compose ps

echo -e "${GREEN}服务启动完成！${NC}"
echo -e "${YELLOW}用户管理命令:${NC}"
echo -e "  查看用户: ./manage_users.py list"
echo -e "  添加用户: ./manage_users.py add <用户ID> <密码>"
echo -e "  删除用户: ./manage_users.py remove <用户ID>"
echo -e "  禁用用户: ./manage_users.py disable <用户ID>"
echo -e "  启用用户: ./manage_users.py enable <用户ID>"
echo -e "  重新加载: ./manage_users.py reload"
echo -e "${YELLOW}初始用户信息:${NC}"
echo -e "用户: superss"
echo -e "路径: ws://your-server-ip/ws/superss"
echo -e "密码: sssuper"
echo -e "连接限制: 2"
echo -e "${YELLOW}健康检查: http://your-server-ip/health${NC}"
