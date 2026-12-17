# partition_client.py
# Author: William Richmond
# Date: 2024-11-16
# Class: CYBR-260-45
# Assignment: MBR Partition Client
# Description: Sends extracted partition entry to the server.
# Revised on:

import socket


class PartitionClient:
    """Send one 16-byte entry; let callers distinguish failure from success."""

    def __init__(self, host='127.0.0.1', port=65432):
        self.host = host
        self.port = port

    def send_partition_data(self, partition_data):
        if len(partition_data) != 16:
            raise ValueError('Partition data must be exactly 16 bytes.')
        with socket.create_connection((self.host, self.port), timeout=5) as connection:
            connection.sendall(partition_data)


if __name__ == '__main__':
    from pathlib import Path
    from mbr_parser import MBRParser

    parser = MBRParser(Path(__file__).parent / 'resources' / 'block.dd')
    parser.read_mbr()
    PartitionClient().send_partition_data(parser.extract_first_partition())
