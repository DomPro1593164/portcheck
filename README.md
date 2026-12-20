# portcheck

A lightweight, zero-dependency Python CLI tool to check TCP ports and HTTP(S) endpoints with latency output and script-friendly exit codes.

## Requirements

- Python 3.8 or newer (uses the standard library only)

## Usage

Check one or multiple TCP and HTTP targets:

```bash
python3 portcheck.py 127.0.0.1:22 [https://example.com](https://example.com)
