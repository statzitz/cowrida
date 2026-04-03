Cowrida
===

see https://git.ahur.ac/statzitz/cowrida.git
Dead simple SSH honeypot.

# Features

- [x] SSH
- [x] Interface with Docker
- [x] Command logging
- [x] Deploy via Docker compose
- [x] Various username/password pairs accepted
  - [x] Ability to chose which username or password can be used to connect to the honeypot

# Deployment instructions

**DISCLAMER:** Cowrida does not provide any kind of firewall or networking protection; it must be externally defined.

```sh
$ ./build_all.sh
$ docker compose up -d
```

