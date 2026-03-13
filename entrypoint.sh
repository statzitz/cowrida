#!/usr/bin/env sh
set -x
pwd
sock_gid=$(stat -c %g /run/docker.sock)
addgroup --gid "$sock_gid" --system docker
adduser cowrida docker
exec su -c "$*" cowrida
