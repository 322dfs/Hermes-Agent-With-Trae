FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y \
    git \
    curl \
    wget \
    vim \
    nano \
    openssh-server \
    sudo \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -s /bin/bash hermes && \
    echo "hermes:hermes" | chpasswd && \
    mkdir -p /workspace && \
    chown -R hermes:hermes /workspace

RUN pip install --no-cache-dir \
    openai \
    anthropic \
    google-generativeai \
    langchain \
    langchain-openai \
    langchain-anthropic \
    fastapi \
    uvicorn \
    python-dotenv \
    aiofiles \
    requests \
    pillow \
    python-multipart

WORKDIR /workspace

USER hermes

COPY start.sh /workspace/start.sh
RUN chmod +x /workspace/start.sh

EXPOSE 8000 2222

CMD ["/workspace/start.sh"]