#!/usr/bin/env python3
"""Song Detector — sing a song, we'll find it."""

import argparse
from song_detector.bot import run


def main():
    parser = argparse.ArgumentParser(
        description="Sing a song and let Song Detector identify it."
    )
    parser.add_argument(
        "--duration",
        "-d",
        type=int,
        default=15,
        help="How many seconds to record (default: 15)",
    )
    args = parser.parse_args()
    run(record_seconds=args.duration)


if __name__ == "__main__":
    main()
