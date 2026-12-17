# server.py
# Author: William Richmond
# Date: 2024-11-16
# Class: CYBR-260-45
# Assignment: MBR Partition Extraction Server
# Description: Receives partition entry and displays its details.
# Revised on:

import logging
import socket
import struct

logger = logging.getLogger(__name__)


def receive_partition(connection):
    """TCP may split a single send into multiple receives."""
    data = bytearray()
    while len(data) < 16:
        chunk = connection.recv(16 - len(data))
        if not chunk:
            raise ValueError('Connection closed before a complete partition arrived.')
        data.extend(chunk)
    return bytes(data)


def parse_partition_entry(partition_entry):
    if len(partition_entry) != 16:
        raise ValueError('Partition entry must be exactly 16 bytes.')
    status = partition_entry[0]
    if status not in (0x00, 0x80):
        raise ValueError('Partition status must be inactive (0x00) or active (0x80).')
    return {
        'active': status == 0x80,
        'partition_type': partition_entry[4],
        'start_lba': struct.unpack('<I', partition_entry[8:12])[0],
    }


def start_server(host='127.0.0.1', port=65432, ready=None):
    """Handle one local demonstration connection, then close the listener."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.settimeout(5)
        listener.bind((host, port))
        listener.listen(1)
        if ready is not None:
            ready(listener.getsockname()[1])
        connection, address = listener.accept()
        with connection:
            connection.settimeout(5)
            details = parse_partition_entry(receive_partition(connection))
        logger.info('Received entry from %s: %s', address, details)
        print('Drive Status:', 'Active' if details['active'] else 'Inactive')
        print('Partition Type:', hex(details['partition_type']))
        print('Starting Address (LBA):', details['start_lba'])
        return details


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    start_server()
