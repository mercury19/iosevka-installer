#!/usr/bin/env python3

import pathlib
import subprocess
import config

def install(conf='config.toml'):
    stuff = config.load_config(conf)

    stuff['install'].mkdir(parents=True, exist_ok=True)

    for fontfile in stuff['output'].iterdir():
        fontfile.copy_into(stuff['install'])

    subprocess.run('fc-cache -f', shell=True)

    subprocess.run(f'fc-list : family | sort -u | grep {stuff['id']}', shell=True)
    
