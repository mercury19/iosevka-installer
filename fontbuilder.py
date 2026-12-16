#!/usr/bin/env python3

import argparse
import build
import install
from config import load_config

parser = argparse.ArgumentParser()
parser.add_argument('-c', '--config', default='config.toml')
subparsers = parser.add_subparsers(required=True)

build_parser = subparsers.add_parser('build')
build_parser.set_defaults(func=build.build)


def main():
    args = parser.parse_args()
    cfg = load_config(args.config)
    args.func(cfg)

if __name__ == '__main__':
    main()
