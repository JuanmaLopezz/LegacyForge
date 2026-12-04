"""Command-line entry point."""

import argparse
from importlib.metadata import version


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="legacyforge", description=__doc__)
    parser.add_argument("--version", action="version", version=version("legacyforge"))
    parser.parse_args(argv)
    parser.print_help()
    return 0
