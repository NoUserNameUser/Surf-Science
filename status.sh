#!/bin/bash

BLUE='\033[0;34m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}=== 服务状态 ===${NC}"

echo -e "${YELLOW}容器状态:${NC}"
docker-compose ps

echo -e "\n${YELLOW}最近日志:${NC}"
docker-compose logs --tail=5

echo -e "\n${YELLOW}Shadowsocks 状态:${NC}"
docker-compose exec ss_v2ray supervisorctl status 2>/dev/null || echo "容器未运行"

echo -e "\n${GREEN}状态检查完成！${NC}"
