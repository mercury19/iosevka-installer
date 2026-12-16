#!/usr/bin/env python3

import tomllib
import pathlib

# Ok here we go. Let's see if I can set up a full run of all the paths I'll need. I'm going to return path objects, preferable.

def load_config(file):
    config = pathlib.Path(file).resolve()
    print(config)
    if config.is_file():
        print('Config file found.')
    with config.open('rb') as f:
        dirs = tomllib.load(f)['paths']
        
    for key in dirs:
        dirs[key] = pathlib.Path(dirs[key]).resolve()

    with dirs['plans'].open('rb') as s:
        p = tomllib.load(s)
    dirs['id'] = list(p['buildPlans'].keys())[0]
    dirs['family'] = p['buildPlans'][dirs['id']]['family']

    dirs['ttf'] = pathlib.Path(f'{dirs['iosevka']}/dist/{dirs['id']}/TTF').resolve()

    dirs['stage'] = pathlib.Path(f'./output').resolve()
    dirs['stage'].mkdir(parents=True, exist_ok=True)


    # ok testing and fucking around time.
    
    # default = pathlib.Path(f'{dirs['iosevka']}/build-plans.toml')
    # dims = ['weights', 'slopes', 'widths']
    # dimensions = {}
    
    # with dirs['plans'].open('rb') as priv:
        # contents = tomllib.load(priv)
    
    # privkeys = contents['buildPlans'][dirs['id']]
    # print(privkeys.keys())
    # for d in dims:
        # if d in privkeys:
            # dimensions[d] = list(privkeys[d])
    # print(dimensions)

    return dirs




