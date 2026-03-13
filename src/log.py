"""
Module for logging events in Cowrie format
"""

import datetime
import json
from pathlib import Path
import os


def log(data: dict) -> None:
    """
    Log events in Cowrie format
    """
    data.update(
        {'timestamp': datetime.datetime.now(tz=datetime.UTC).isoformat()}
    )

    print(data)

    with Path.open(
        os.getenv('COWRIE_OUTPUT_JSON_FILE', 'cowrie.json'), 'a'
    ) as logfile:
        logfile.write(json.dumps(data) + '\n')
