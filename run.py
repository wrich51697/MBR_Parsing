# run.py
# Author: William Richmond
# Date: 2024-11-16
# Class: CYBR-260-45
# Assignment: MBR Parsing Program Entry Point
# Description: Single entry point to start the server, parse the MBR, and send data to the server.
# Revised on:

import argparse
import logging
from pathlib import Path
import queue
import threading

from mbr_parser import MBRParser
from partition_client import PartitionClient
from server import start_server


def main(argv=None):
    arguments = argparse.ArgumentParser(description='Inspect the first partition of an MBR image.')
    arguments.add_argument('image', nargs='?', default=Path(__file__).parent / 'resources' / 'block.dd')
    args = arguments.parse_args(argv)
    logging.basicConfig(level=logging.INFO)
    try:
        parser = MBRParser(args.image)
        parser.read_mbr()
        entry = parser.extract_first_partition()
        # Let the OS select a free local port; signal readiness instead of sleeping.
        ready = queue.Queue()
        errors = []

        def serve():
            try:
                start_server(port=0, ready=lambda port: ready.put(port))
            except Exception as error:
                errors.append(error)
                ready.put(None)

        thread = threading.Thread(target=serve, daemon=True)
        thread.start()
        try:
            port = ready.get(timeout=6)
            if port is None:
                raise errors[0]
            PartitionClient(port=port).send_partition_data(entry)
        finally:
            thread.join(timeout=6)
        if thread.is_alive():
            raise TimeoutError('The demonstration server did not finish.')
        if errors:
            raise errors[0]
        return 0
    except (OSError, ValueError, queue.Empty) as error:
        logging.error('MBR demonstration failed: %s', error)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
