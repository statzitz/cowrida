#!/bin/sh

docker image rm custom/vulnerable:latest
docker image rm cowrida-cowrida:latest
docker build . -f vulnerable.Dockerfile -t custom/vulnerable:latest --no-cache
docker build . -t cowrida-cowrida:latest --no-cache
