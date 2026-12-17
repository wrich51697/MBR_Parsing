# Author: William Richmond
# Original coursework: CYBR-260-45, November 2024
# Description: Regression tests for binary parsing and local transport boundaries.
import struct
import tempfile
from pathlib import Path
import unittest
from unittest.mock import Mock

from mbr_parser import MBRParser
from partition_client import PartitionClient
from server import parse_partition_entry, receive_partition
from run import main


class TestMBRParser(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.image = Path(self.directory.name) / 'sample.dd'
        self.entry = bytearray(16)
        self.entry[0] = 0x80
        self.entry[4] = 0x83
        struct.pack_into('<I', self.entry, 8, 2048)
        self.record = bytearray(512)
        self.record[446:462] = self.entry
        self.record[510:512] = b'\x55\xaa'
        self.image.write_bytes(self.record)

    def test_known_values(self):
        parser = MBRParser(self.image)
        parser.read_mbr()
        self.assertEqual(parse_partition_entry(parser.extract_first_partition()),
                         {'active': True, 'partition_type': 0x83, 'start_lba': 2048})

    def test_inactive_entry(self):
        self.entry[0] = 0
        self.assertFalse(parse_partition_entry(self.entry)['active'])

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            MBRParser(self.image.with_name('missing.dd'))

    def test_extract_before_read(self):
        with self.assertRaises(ValueError):
            MBRParser(self.image).extract_first_partition()

    def test_short_or_invalid_record(self):
        for data in (b'', b'x' * 511, b'x' * 512):
            with self.subTest(length=len(data)):
                self.image.write_bytes(data)
                with self.assertRaises(ValueError):
                    MBRParser(self.image).read_mbr()

    def test_failed_reread_clears_state(self):
        parser = MBRParser(self.image)
        parser.read_mbr()
        self.image.write_bytes(b'')
        with self.assertRaises(ValueError):
            parser.read_mbr()
        with self.assertRaises(ValueError):
            parser.extract_first_partition()

    def test_invalid_partition(self):
        for entry in (b'', bytes(15), bytes(17), bytes([1]) + bytes(15)):
            with self.subTest(entry=entry), self.assertRaises(ValueError):
                parse_partition_entry(entry)

    def test_fragmented_tcp_message(self):
        connection = Mock()
        connection.recv.side_effect = [bytes(self.entry[:3]), bytes(self.entry[3:9]), bytes(self.entry[9:])]
        self.assertEqual(receive_partition(connection), bytes(self.entry))

    def test_truncated_tcp_message(self):
        connection = Mock()
        connection.recv.side_effect = [bytes(4), b'']
        with self.assertRaises(ValueError):
            receive_partition(connection)

    def test_client_rejects_invalid_length(self):
        with self.assertRaises(ValueError):
            PartitionClient().send_partition_data(b'')

    def test_local_round_trip(self):
        self.assertEqual(main([str(self.image)]), 0)

    def test_cli_reports_invalid_image(self):
        self.image.write_bytes(b'')
        self.assertEqual(main([str(self.image)]), 1)
