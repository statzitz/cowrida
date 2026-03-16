FROM docker.io/ubuntu:20.04

RUN apt update -y
RUN apt upgrade -y

COPY fake_bin/uname /bin/./uname
RUN chmod ugo+rx /bin/./uname 

RUN apt install e2fsprogs -y

WORKDIR /root
USER root
RUN mkdir -p /root/.ssh

CMD ["bash", "-li"]
