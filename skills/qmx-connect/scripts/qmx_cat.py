#!/usr/bin/env python3
"""Enumerate Linux serial devices and query QMX VFO A."""
import argparse
import fcntl
import glob
import json
import os
import re
import select
import stat
import termios
import time
import tty


def probe(port):
    if not stat.S_ISCHR(os.stat(port).st_mode):
        raise ValueError("Select a serial character device.")
    fd = os.open(port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    try:
        fcntl.ioctl(fd, termios.TIOCEXCL)
        original = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            settings = termios.tcgetattr(fd)
            settings[2] &= ~(termios.PARENB | termios.CSTOPB | termios.CRTSCTS)
            settings[2] |= termios.CLOCAL | termios.CREAD
            settings[4] = settings[5] = termios.B115200
            termios.tcsetattr(fd, termios.TCSANOW, settings)
            termios.tcflush(fd, termios.TCIFLUSH)
            if os.write(fd, b"FA;") != 3:
                raise OSError("Incomplete CAT write.")
            deadline = time.monotonic() + 2
            response = b""
            while select.select([fd], [], [], max(0, deadline - time.monotonic()))[0]:
                chunk = os.read(fd, 1024)
                if not chunk:
                    raise OSError("Serial device disconnected.")
                response += chunk
                match = re.search(rb"FA([0-9]{11});", response)
                if match:
                    return int(match.group(1))
                response = response[-12:]
                if time.monotonic() >= deadline:
                    break
            raise ValueError("No valid FA reply. Check the CAT port, competing clients, and terminal mode.")
        finally:
            termios.tcsetattr(fd, termios.TCSANOW, original)
    finally:
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="List visible serial paths without opening them")
    commands.add_parser("probe", help="Read VFO A from the selected CAT port").add_argument(
        "--port", required=True
    )
    args = parser.parse_args()
    if args.command == "list":
        paths = sorted(
            glob.glob("/dev/serial/by-id/*")
            + glob.glob("/dev/serial/by-path/*")
            + glob.glob("/dev/ttyACM*")
        )
        print(json.dumps([{"path": path, "device": os.path.realpath(path)} for path in paths]))
        return
    try:
        print(json.dumps({"port": args.port, "vfo_a_hz": probe(args.port)}))
    except (OSError, ValueError, termios.error) as exc:
        parser.exit(1, f"qmx-cat: {exc}\n")


if __name__ == "__main__":
    main()
