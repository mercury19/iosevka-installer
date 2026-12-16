#!/usr/bin/env python3

import pathlib
import subprocess
from config import load_config

def install(config):
    config['install'].mkdir(parents=True, exist_ok=True)


    for fontfile in config['output'].glob('*.ttf'):
        fontfile.copy_into(config['install'])

    subprocess.run(shlex.split('fc-cache -f'))

    subprocess.run(shlec.split(f'fc-list : family | sort -u | grep {stuff['family']} Nerd Font'))
    

def uninstall():
    pass
