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

    def run_container(self, command: bytes) -> (int, subprocess.Popen):
        """
        Start a new container and return a handle for the process
        """
        print('Creating container')
        if len(command) != 0:
            process = subprocess.Popen(
                [
                    '/usr/bin/docker',
                    'run',
                    '--memory=200m',
                    '--cpus=.05',
                    '--cpuset-cpus=0-3',
                    '--rm',
                    'custom/vulnerable:latest',
                    'bash',
                    '-c',
                    command,
                ],
                stdout=subprocess.PIPE,
                stdin=subprocess.DEVNULL,
                stderr=subprocess.STDOUT,
                text=False,
                close_fds=True,
            )
            return process.stdout.fileno(), process
        pseudo_term = pty.openpty()
        process = subprocess.Popen(
            [
                '/usr/bin/docker',
                'run',
                '--memory=200m',
                '--cpus=.05',
                '--cpuset-cpus=0-3',
                '--rm',
                '-it',
                'custom/vulnerable:latest',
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
