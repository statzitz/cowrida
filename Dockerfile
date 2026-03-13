FROM docker.io/library/python:3.14-alpine

RUN apk update
RUN apk upgrade --no-cache
RUN apk add --no-cache docker openssh-keygen

COPY pyproject.toml README.md /usr/local/cowrida/
COPY src/ /usr/local/cowrida/src/

WORKDIR /usr/local/cowrida

RUN pip install .

RUN ssh-keygen -f id_rsa -t rsa

RUN adduser -D cowrida

RUN chown cowrida id_rsa

USER cowrida

EXPOSE 2026

ENV PYTHONUNBUFFERED=1

CMD ["python", "src/main.py"]
