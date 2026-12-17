# mbr_parser.py
# Author: William Richmond
# Date: 2024-11-16
# Class: CYBR-260-45
# Assignment: MBR Parsing
# Description: Contains the MBRParser class to parse the Master Boot Record (MBR) from a .dd file.
# Revised on: 2024-11-16

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class MBRParser:
    """Read an image without modifying it; extract only the first MBR entry."""

    def __init__(self, filename):
        self.filename = Path(filename)
        if not self.filename.is_file():
            raise FileNotFoundError(self.filename)
        self.mbr = None

    def read_mbr(self):
        # Clear stale state so a failed reread cannot expose an older record.
        self.mbr = None
        with self.filename.open('rb') as image:
            record = image.read(512)
        if len(record) != 512:
            raise ValueError('MBR data is incomplete: expected 512 bytes.')
        if record[510:512] != b'\x55\xaa':
            raise ValueError('Invalid MBR signature.')
        self.mbr = record
        logger.info('Read MBR from %s', self.filename)

    def extract_first_partition(self):
        if self.mbr is None:
            raise ValueError('Call read_mbr() before extracting a partition.')
        return self.mbr[446:462]
