#!/usr/bin/env python3

import tomllib
import pathlib

# Ok here we go. Let's see if I can set up a full run of all the paths I'll need. I'm going to return path objects, preferable.

def load_config(file='config.toml'):
    config = pathlib.Path(file).resolve()
    print(config)
    if config.is_file():
        print('Config file found.')
    with config.open('rb') as f:
        dirs = tomllib.load(f)['paths']
        
    for key in dirs:
        dirs[key] = pathlib.Path(dirs[key]).resolve()

    with dirs['plans'].open('r', encoding='utf-8') as s:
        dirs['id'] = s.readline().removeprefix('[buildPlans.').removesuffix(']\n')

    dirs['ttf'] = pathlib.Path(f'{dirs['iosevka']}/dist/{dirs['id']}/TTF').resolve()

    return dirs



