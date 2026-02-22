ARG PYTHON_VERSION=3.14

FROM python:${PYTHON_VERSION}-alpine

ARG SOURCE_DATE_EPOCH=1769981319

RUN apk add --no-cache bash curl build-base linux-headers gfortran git

WORKDIR /app
RUN chown -R 1001:1001 /app
USER 1001:1001

ADD image/healthcheck.sh .
ADD requirements.txt .
RUN python3 -m venv .venv && \
    source ./.venv/bin/activate && \
    pip install --no-cache-dir --upgrade pip setuptools && \
    pip install --no-cache-dir -r ./requirements.txt

ADD histphon ./histphon
ADD phonUtils ./phonUtils
ADD datasets ./datasets

CMD ["./.venv/bin/fastapi", "run", "histphon/server/main.py", "--forwarded-allow-ips=\"*\""]
