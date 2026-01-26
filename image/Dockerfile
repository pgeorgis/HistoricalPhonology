FROM python:3.12-alpine

RUN apk add --no-cache bash build-base linux-headers gfortran git

WORKDIR /app
ADD requirements.txt .
RUN pip install --no-cache-dir -r ./requirements.txt

ADD histphon ./histphon
ADD phonUtils ./phonUtils
ADD datasets ./datasets
CMD ["python", "histphon/server/main.py"]
