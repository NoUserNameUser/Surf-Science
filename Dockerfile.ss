FROM python:3.9-alpine

# 安装必要的包
RUN apk add --no-cache \
    git \
    wget \
    curl \
    bash \
    supervisor \
    && rm -rf /var/cache/apk/*

# 安装 Shadowsocks
RUN pip3 install --no-cache-dir shadowsocks

# 安装 v2ray-plugin
RUN wget -O /tmp/v2ray-plugin.tar.gz https://github.com/shadowsocks/v2ray-plugin/releases/download/v1.3.2/v2ray-plugin-linux-amd64-v1.3.2.tar.gz \
    && tar -xzf /tmp/v2ray-plugin.tar.gz -C /usr/local/bin/ \
    && mv /usr/local/bin/v2ray-plugin_linux_amd64 /usr/local/bin/v2ray-plugin \
    && chmod +x /usr/local/bin/v2ray-plugin \
    && rm -f /tmp/v2ray-plugin.tar.gz

# 创建必要的目录
RUN mkdir -p /config /logs /etc/supervisor.d /usr/local/bin

# 复制启动脚本和配置生成脚本
COPY entrypoint.sh /entrypoint.sh
COPY generate_configs.py /usr/local/bin/generate_configs.py
RUN chmod +x /entrypoint.sh /usr/local/bin/generate_configs.py

EXPOSE 10001-10010

ENTRYPOINT ["/entrypoint.sh"]
