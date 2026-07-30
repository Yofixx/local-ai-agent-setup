FROM ghcr.io/open-webui/open-webui:main

# 安装自定义 Python 依赖（用于 docx、excel、爬虫等工具）
RUN pip install --no-cache-dir \
    python-docx \
    openpyxl \
    beautifulsoup4 \
    lxml \
    pandas \
    requests \
    pymysql

# 可选：离线模式，防止启动时联网下载模型
ENV HF_HUB_OFFLINE=1