FROM docker.io/library/python:3.14-alpine

RUN apk update
RUN apk upgrade --no-cache
RUN apk add --no-cache docker openssh-keygen

COPY pyproject.toml README.md /usr/local/cowrida/
COPY src/ /usr/local/cowrida/src/
COPY ./entrypoint.sh /

WORKDIR /usr/local/cowrida

RUN pip install .

RUN ssh-keygen -f id_rsa -t rsa

RUN adduser -D cowrida

RUN delgroup docker

EXPOSE 2026

RUN mkdir -p /home/cowrida/cowrie/log

ENV COWRIE_OUTPUT_JSON_FILE=/home/cowrida/cowrie/log/cowrie.json

ENV PYTHONUNBUFFERED=1

RUN mkdir -p /home/cowrida/cowrie/log

RUN chown -R cowrida . /home/cowrida

ENV COWRIE_OUTPUT_JSON_FILE=/home/cowrida/cowrie/log/cowrie.json

ENTRYPOINT ["sh", "/entrypoint.sh"]
CMD ["python", "src/main.py"]
