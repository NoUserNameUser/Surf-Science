#!/bin/bash

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}停止服务...${NC}"
docker-compose down
echo -e "${GREEN}服务已停止！${NC}"
