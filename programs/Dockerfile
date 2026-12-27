FROM python:3.10-slim
WORKDIR /usr/src/app

RUN apt-get update && apt-get install -y --no-install-recommends default-mysql-client \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY programs programs
CMD ["python", "gui.py"]
