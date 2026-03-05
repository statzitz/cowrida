"""
The ssh module, this is where everything related to ssh happen
"""

import paramiko


class Ssh(paramiko.ServerInterface):
    """
    SSH class
    """

    def check_channel_request(self, kind, chanid):
        if kind == 'session':
            return paramiko.OPEN_SUCCEEDED
        return paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED

    def check_channel_pty_request(
        self, channel, term, width, height, pixelwidth, pixelheight, modes
    ) -> bool:
        return True

    def check_channel_shell_request(self, channel) -> bool:
        return True

    def check_auth_password(self, username: str, password: str):
        if (username == 'admin') and (password == 'password'):  # noqa: S105
            return paramiko.AUTH_SUCCESSFUL
        return paramiko.AUTH_FAILED
