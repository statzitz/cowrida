"""
Main module, its the launcher
"""

from pathlib import Path

import yaml

from server import Server

if __name__ == '__main__':
    server = Server('id_rsa')
    with Path.open('/etc/cowrida.yaml') as yaml_config:
        config = yaml.safe_load(yaml_config)

    server.start(config=config)
