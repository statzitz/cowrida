FROM python:3.14-alpine
WORKDIR /usr/local

COPY ./ ./cowrida
RUN pip install ./cowrida
EXPOSE 2026

RUN apk update
RUN apk upgrade
RUN apk add openssh-keygen docker

RUN adduser -S viyurz
RUN addgroup -S viyurz
RUN chown viyurz:viyurz -R cowrida
USER viyurz

WORKDIR /usr/local/cowrida
RUN ssh-keygen -f id_rsa -t rsa


CMD ["python", "src/main.py"]
