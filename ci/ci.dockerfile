FROM alpine

RUN apk add --no-cache bash

COPY install-dependencies.sh .

RUN ./install-dependencies.sh
