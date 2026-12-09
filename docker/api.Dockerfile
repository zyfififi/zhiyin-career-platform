# 使用轻量级Python基础镜像
FROM python:3.13-slim-bookworm
COPY --from=ghcr.io/astral-sh/uv:0.11.26 /uv /uvx /bin/
COPY --from=node:24-slim /usr/local/bin /usr/local/bin
COPY --from=node:24-slim /usr/local/lib/node_modules /usr/local/lib/node_modules
COPY --from=node:24-slim /usr/local/include /usr/local/include
COPY --from=node:24-slim /usr/local/share /usr/local/share

# 设置工作目录
WORKDIR /app

# 环境变量设置
ENV TZ=Asia/Shanghai \
    UV_PROJECT_ENVIRONMENT="/usr/local" \
    UV_COMPILE_BYTECODE=1 \
    DEBIAN_FRONTEND=noninteractive

# Do not bake a developer-machine proxy into the production image. The build
# uses the configured package mirrors directly; an enterprise proxy can be
# supplied by the ECS build environment when required.
ENV no_proxy=localhost,127.0.0.1,host.docker.internal,.tsinghua.edu.cn,.npmmirror.com \
    NO_PROXY=localhost,127.0.0.1,host.docker.internal,.tsinghua.edu.cn,.npmmirror.com

# 设置 npm 镜像源，为 MCP 和 Skills 安装依赖
RUN npm config set registry https://registry.npmmirror.com --global \
    && npm cache clean --force

# 设置代理和时区，更换镜像源，安装系统依赖 - 合并为一个RUN减少层数
RUN set -ex \
    # (A) 设置时区
    && ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone \
    # (B) 替换清华源 (针对 Debian Bookworm 的新版格式)
    && sed -i 's|deb.debian.org|mirrors.aliyun.com|g' /etc/apt/sources.list.d/debian.sources \
    && sed -i 's|security.debian.org/debian-security|mirrors.aliyun.com/debian-security|g' /etc/apt/sources.list.d/debian.sources \
    # (C) 安装必要的系统库
    && apt-get update \
    && apt-get install -y --no-install-recommends --fix-missing \
        curl \
        ffmpeg \
        fonts-liberation \
        fonts-noto-cjk \
        git \
        libsm6 \
        libxext6 \
        libreoffice-impress-nogui \
        libreoffice-writer-nogui \
    # (D) 清理垃圾，减小体积
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# 复制项目配置文件
COPY backend/pyproject.toml /app/pyproject.toml
COPY backend/.python-version /app/.python-version
COPY backend/uv.lock /app/uv.lock

# The lock is generated from a public PyPI-compatible index.  Keep the
# replacement as a no-op-safe compatibility step for older lock files that
# still contain the blocked Tsinghua host.
RUN sed -i \
    -e 's#pypi\.tuna\.tsinghua\.edu\.cn#mirrors.aliyun.com/pypi#g' \
    /app/uv.lock

# 先复制 package 目录，因为 pyproject.toml 中 yuxi = { path = "package", editable = true }
COPY backend/package /app/package

# 如果网络还是不好，可以在后面添加 --index-url https://mirrors.aliyun.com/pypi/simple/
# 本地代理网络下大包下载较慢，放宽 uv 下载超时
ENV UV_HTTP_TIMEOUT=300
RUN uv sync --no-cache --group test --no-dev --frozen \
    --default-index https://mirrors.aliyun.com/pypi/simple/

# 复制 server 代码
COPY backend/server /app/server

# Keep operational data-maintenance scripts in the image.  In particular,
# rebuild_matching_snapshot.py is the supported MySQL snapshot publication
# path used after importing or updating raw zhiyin_jobs data.
COPY backend/scripts /app/scripts
