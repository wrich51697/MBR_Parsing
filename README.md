# MBR Parsing

Python coursework by William Richmond for CYBR-260-45 (November 2024), maintained as a small binary-data and socket-programming example.

## Scope

Reads the first 512 bytes of a disk image, checks its MBR signature, and extracts **only the first 16-byte partition entry**. A local TCP client sends that entry to a single-connection server, which displays its active status, partition type, and little-endian starting LBA.

This is an educational image parser, not a complete partition validator or forensic tool. It does not parse GPT, extended partitions, the other three MBR entries, or filesystem contents. It never writes to the input image. The TCP demonstration has no authentication or encryption and is intended for localhost only.

## Run

Requires Python 3.10 or newer; no third-party packages.

```sh
git clone https://github.com/wrich51697/MBR_Parsing.git
cd MBR_Parsing
python run.py
python run.py path/to/image.dd
```

The combined demo chooses an available loopback port and waits for listener readiness. Failures return a nonzero exit code. To run the components separately, start `python server.py` in one terminal and `python partition_client.py` in another (port 65432).

## Verification

```sh
python -m unittest discover -s tests -v
```

Tests cover known binary values, missing/truncated images, signatures, stale parser state, partition boundaries, fragmented TCP reads, and an actual loopback round trip. These checks do not establish forensic correctness for arbitrary images.

## Files

- `mbr_parser.py`: read and extract binary data.
- `partition_client.py`, `server.py`: local transport and interpretation.
- `run.py`: coordinated demonstration.
- `resources/block.dd`: original coursework sample image.
- `Docs/mbr_structure.txt`: coursework structure notes.
- `tests/`: regression tests. Runtime logs and IDE settings are excluded.

Original coursework dates remain in source headers. The portfolio maintenance changes strengthen validation, transport handling, and reproducibility; they do not expand this into a complete disk-analysis product.

## Author and license

William Richmond — [portfolio](https://www.wbr.it.com/). MIT license; see LICENSE.
