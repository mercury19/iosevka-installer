#!/usr/bin/env python3

import config
import build
import install


def main():
    build.build()
    install.install()

if __name__ == '__main__':
    main()
