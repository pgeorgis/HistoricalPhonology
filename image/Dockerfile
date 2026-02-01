ARG PYTHON_VERSION=3.12

FROM python:${PYTHON_VERSION}-alpine

RUN apk add --no-cache bash build-base linux-headers gfortran git

USER 1001:1001
WORKDIR /app
ADD requirements.txt .
RUN pip install --no-cache-dir -r ./requirements.txt

ADD histphon ./histphon
ADD phonUtils ./phonUtils
ADD datasets ./datasets
CMD ["./histphon/server/prod.sh"]
