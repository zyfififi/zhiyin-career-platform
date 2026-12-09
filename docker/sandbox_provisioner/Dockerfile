FROM python:3.13-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Never bake a developer-machine proxy into the ECS image.  An enterprise
# proxy, if required, is supplied explicitly by the deployment environment.
ENV no_proxy=localhost,127.0.0.1,host.docker.internal,.tsinghua.edu.cn,.npmmirror.com \
    NO_PROXY=localhost,127.0.0.1,host.docker.internal,.tsinghua.edu.cn,.npmmirror.com

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt --index https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com

COPY app.py /app/app.py

EXPOSE 8002

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8002"]
