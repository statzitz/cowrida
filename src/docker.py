"""
Interaction with Docker
"""

import subprocess
import pty
from os import close


class Docker:
    """
    Docker wrapper
    """

    def __init__(self) -> None:
        """
        Construct class
        """

    def run_container(self) -> (int, subprocess.Popen):
        """
        Start a new container and return a handle for the process
        """
        print('Creating container')
        pseudo_term = pty.openpty()
        process = subprocess.Popen(
            [
                '/usr/bin/docker',
                'run',
                '--rm',
                '-it',
                'docker.io/ubuntu:latest',
                'bash',
                '-li',
            ],
            stdout=pseudo_term[1],
            stdin=pseudo_term[1],
            stderr=pseudo_term[1],
            start_new_session=True,
            text=False,
            close_fds=True,
        )
        close(pseudo_term[1])
        return pseudo_term[0], process
