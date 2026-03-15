"""
Module defining the Server Class, it define a basic ssh server
"""

from __future__ import annotations
import log
import paramiko
import socket
import threading
import os
from ssh import Ssh
from sys import platform
from docker import Docker
from typing import TYPE_CHECKING
from random import randrange

if TYPE_CHECKING:
    from subprocess import Popen


class Server:
    """
    The class Server
    """

    def __init__(
        self, host_key_file: str, host_key_file_password: str | None = None
    ) -> None:
        """
        Init of the server class
        """
        self._config: dict = None

        self._is_running = threading.Event()
        self._socket = None
        self.client_shell = None
        self._listen_thread = None
        self._host_key = paramiko.RSAKey.from_private_key_file(
            host_key_file, host_key_file_password
        )
        self.docker_client = Docker()

    def start(
        self,
        *,
        config: dict,
        port: int = 2026,
        timeout: int = 1,
    ) -> None:
        """
        Start the server
        """
        if not self._is_running.is_set():
            if config:
                print(f'This is the config currently in use: {config}')
                self._config = config

            self._is_running.set()

            self._socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self._socket.setsockopt(
                socket.SOL_SOCKET,
                socket.SO_REUSEADDR,
                True,
            )

            if platform == 'linux' or platform == 'linux2':
                self._socket.setsockopt(
                    socket.SOL_SOCKET,
                    socket.SO_REUSEPORT,
                    True,
                )

            self._socket.settimeout(timeout)
            self._socket.bind(('', port))

            self._listen_thread = threading.Thread(target=self._listen)
            self._listen_thread.start()

    def stop(self) -> None:
        """
        Stop the server
        """
        if self._is_running.is_set():
            self._is_running.clear()
            self._listen_thread.join()
            self._socket.close()

    def _listen(self) -> None:
        """
        Check periodically that a connection is made
        """
        while self._is_running.is_set():
            try:
                self._socket.listen()
                client, _addr = self._socket.accept()
                threading.Thread(
                    target=self.connection_function, args=(client,)
                ).start()
            except TimeoutError:
                pass

    @staticmethod
    def bridge_channel_to_process(
        channel: paramiko.Channel,
        process: Popen,
        terminal: int,
        session_id: str,
    ) -> None:
        """
        Bridge SSH channel to a subprocess
        """

        def read_channel(chan: paramiko.Channel, terminal: int) -> None:
            line = bytearray()

            while True:
                data = chan.recv(1024)
                if len(data) == 0:
                    break
                os.write(terminal, data)

                for byte in data:
                    if byte == ord('\r'):
                        line = line.strip()
                        if len(line) > 0:
                            log.log(
                                {
                                    'eventid': 'cowrie.command.input',
                                    'input': line.decode('utf-8'),
                                    'session': session_id,
                                }
                            )
                        line = bytearray()
                    elif byte == ord('\x7f'):
                        line = line[:-1]
                    else:
                        line.append(byte)

        def write_channel(
            chan: paramiko.Channel,
            terminal: int,
        ) -> None:
            while True:
                try:
                    data = os.read(terminal, 1024)
                except OSError:
                    break # If the terminal is closed by EOF this triggers an OSError
                if len(data) == 0:
                    break
                chan.sendall(data)

        def wait_process(
            process: Popen, channel: paramiko.Channel, terminal: int
        ) -> None:
            process.wait()
            os.close(terminal)
            channel.close()

        threads = [
            threading.Thread(target=read_channel, args=(channel, terminal)),
            threading.Thread(target=write_channel, args=(channel, terminal)),
            threading.Thread(
                target=wait_process, args=(process, channel, terminal)
            ),
        ]

        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        channel.transport.close()

    def connection_function(self, client: socket) -> None:
        """
        Handle the connection of a new ssh client
        """
        try:
            session_id = f'{randrange(16**13):013x}'  # noqa: S311
            session = paramiko.Transport(client)
            session.local_version = "SSH-2.0-OpenSSH_8.9p1-3 Ubuntu-4"
            session.add_server_key(self._host_key)

            log.log(
                {
                    'eventid': 'cowrie.session.connect',
                    'src_ip': session.sock.getpeername()[0],
                    'src_port': session.sock.getpeername()[1],
                    'dst_ip': session.sock.getsockname()[0],
                    'dst_port': session.sock.getsockname()[1],
                    'protocol': 'ssh',
                    'session': session_id,
                }
            )

            server = Ssh(self._config, session_id, self)
            try:
                session.start_server(server=server)
            except paramiko.SSHException:
                return

            # remote_version undefined avant de call session.start_server()
            log.log(
                {
                    'eventid': 'cowrie.client.version',
                    'src_ip': session.sock.getpeername()[0],
                    'version': session.remote_version,
                    'session': session_id,
                }
            )

            channel = session.accept()
            if channel:
                # Keep reference to channel to avoid GC close
                server.channel = channel
        # In case the connection is close, it will make an OSError
        except OSError as e:
            print(e)
