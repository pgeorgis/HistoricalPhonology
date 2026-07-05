ARG PYTHON_VERSION=3.14

FROM python:${PYTHON_VERSION}-slim

ARG SOURCE_DATE_EPOCH=1769981319

RUN apt-get update && \
    apt-get install -y --no-install-recommends curl build-essential && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app
RUN chown -R 1001:1001 /app
USER 1001:1001

ADD image/healthcheck.sh .
ADD requirements.txt .

# editdistance has no cp314 wheel and builds from source; its setup links the
# C++ extension with gcc, dropping libstdc++, hence we need to force the compiler
# and the linker to use g++ so libstdc++ is linked.
RUN python3 -m venv .venv && \
    ./.venv/bin/pip install --no-cache-dir --upgrade pip setuptools && \
    CC=g++ CXX=g++ LDSHARED="g++ -shared" \
    ./.venv/bin/pip install --no-cache-dir -r ./requirements.txt

ADD histphon ./histphon
ADD phonUtils ./phonUtils
ADD datasets ./datasets

CMD ["./.venv/bin/fastapi", "run", "histphon/server/main.py", "--forwarded-allow-ips=\"*\""]
