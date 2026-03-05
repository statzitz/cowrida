"""
Module defining the Server Class, it define a basic ssh server
"""

import paramiko
import socket
import threading
from shell import Shell
from ssh import Ssh
from sys import platform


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
        self._is_running = threading.Event()
        self._socket = None
        self.client_shell = None
        self._listen_thread = None
        self._host_key = paramiko.RSAKey.from_private_key_file(
            host_key_file, host_key_file_password
        )

    def start(self, port: int = 2026, timeout: int = 1) -> None:
        """
        Start the server
        """
        if not self._is_running.is_set():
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
                client, addr = self._socket.accept()
                self.connection_function(client)
            except TimeoutError:
                pass

    def connection_function(self, client: socket) -> None:
        """
        Handle the connection of a new ssh client
        """
        try:
            session = paramiko.Transport(client)
            session.add_server_key(self._host_key)

            server = Ssh()
            try:
                session.start_server(server=server)
            except paramiko.SSHException:
                return

            channel = session.accept()
            if channel:
                stdio = channel.makefile('rwU')

                self.client_shell = Shell(stdio, stdio)
                self.client_shell.cmdloop()

            session.close()
        # In case the connection is close, it will make an OSError
        except OSError:
            print('Connection closed')
