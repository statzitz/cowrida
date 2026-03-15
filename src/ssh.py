"""
The ssh module, this is where everything related to ssh happen
"""

from __future__ import annotations

from threading import Thread

import log
import paramiko
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from server import Server


class Ssh(paramiko.ServerInterface):
    """
    SSH class
    """

    session_id: str
    server: Server

    def __init__(self, config: dict, session_id: str, server: Server) -> None:
        """
        Create an ssh listener with a session_id
        """
        self.config = config
        self.session_id = session_id
        self.server = server

    def check_channel_request(self, kind: str, _chanid: int) -> int:
        """
        Determine if a channel request will be granted
        """
        if kind == 'session':
            return paramiko.OPEN_SUCCEEDED
        return paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED

    def check_channel_pty_request(
        self,
        _channel: paramiko.Channel,
        _term: str,
        _width: int,
        _height: int,
        _pixelwidth: int,
        _pixelheight: int,
        _modes: str,
    ) -> bool:
        """
        Determine if a pseudo-terminal can be provided
        """
        return True

    def check_channel_exec_request(
        self, channel: paramiko.Channel, command: bytes
    ) -> bool:
        """
        Determine if a cmd will be provided to the client on the given channel
        """
        log.log(
            {
                'eventid': 'cowrie.command.input',
                'input': command.decode('utf-8'),
                'session': self.session_id,
            }
        )
        terminal, docker_process = self.server.docker_client.run_container(
            command
        )
        print('Bridging SSH socket to Docker socket')
        Thread(
            target=self.server.bridge_channel_to_process,
            args=(channel, docker_process, terminal, self.session_id),
        ).start()
        return True

    def check_channel_shell_request(self, channel: paramiko.Channel) -> bool:
        """
        Determine if a shell will be provided to the client on the given channel
        """
        terminal, docker_process = self.server.docker_client.run_container(b'')
        print('Bridging SSH socket to Docker socket')

        Thread(
            target=self.server.bridge_channel_to_process,
            args=(channel, docker_process, terminal, self.session_id),
        ).start()
        return True

    def check_auth_password(self, username: str, password: str) -> int:
        """
        Handle verification of username and password
        """
        if self.config:
            if self.config.get('allow_user'):
                username_allowed = self.config.get('allow_user')
            if self.config.get('allow_password'):
                password_allowed = self.config.get('allow_password')

        if not username_allowed:
            username_allowed = ['admin']
        if not password_allowed:
            password_allowed = ['password']

        username_check = '*' if '*' in username_allowed else username

        password_check = '*' if '*' in password_allowed else password

        if (username_check in username_allowed) and (
            password_check in password_allowed
        ):
            log.log(
                {
                    'eventid': 'cowrie.login.success',
                    'username': username,
                    'password': password,
                    'session': self.session_id,
                }
            )
            return paramiko.AUTH_SUCCESSFUL

        log.log(
            {
                'eventid': 'cowrie.login.failed',
                'username': username,
                'password': password,
                'session': self.session_id,
            }
        )

        return paramiko.AUTH_FAILED
