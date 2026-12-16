#!/usr/bin/env python3

import tomllib
import pathlib
import itertools
import os

# Ok here we go. Let's see if I can set up a full run of all the paths I'll need. I'm going to return path objects, preferable.

class InvalidDirectoryError(Exception):
    pass

class DuplicateDirectoryError(Exception):
    pass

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

    # build install path
    data = pathlib.Path(os.getenv('$XDG_DATA_HOME') or pahtlib.Path.home())
    dirs['install'] = pathlib.Path(f'{data}/fonts/{dirs['id']}')

    progdir = pathlib.Path(__file__).resolve().parent
    dirs['stage'] = pathlib.Path(f'{progdir}/output').resolve()
    dirs['stage'].mkdir(parents=True, exist_ok=True)

    # Directory validation
    # Check for duplicates first
    revdirs = {}
    for key,value in dirs:
        revdirs.setdefault(value, set()).add(key)

    dupedirs = [k for k,v in revdirs.items() if len(v) > 1]
    if len(dupedirs) > 0:
        dupekeys = [v for k,v in revdirs.items() if len(v) > 1]
        raise DuplicateDirectoryError(f'The following directories are used more than once:\n{dupedirs.join('\n')}\n\nThe following config options have identical values:\n{dupekeys.join('\n'}\n\nPlease make sure all of the directories in your config file are unique.')

    # Check for specific conflicts
    # Nothing should be in the script directory directly
    inscriptdir = []
    for k,v in dirs.items():
        if k != 'plans':
            if v == progdir:
                inscriptdir.append(k)
    if len(inscriptdir) > 0:
        raise InvalidDirectoryError(f'The following config options point to the script location directly:\n{inscriptdir.join('\n')}\n\nPlease use a unique directory for each config option.')

    # Nothing should be inside the iosevka directory, especially not the private build plan.
    iosevkaconflicts = []
    for k,v in dirs.items():
        if k != 'id' and k != 'family' and k != 'iosevka':
            if v.is_relative_to(dirs['iosevka']):
                iosevkaconflicts.append(k)
    if len(iosevkaconflicts) > 0:
        raise InvalidDirectoryError(f'The following config options are within the Iosevka source directory:\n{iosevkaconflicts.join('\n')}\n\nPlease set them outside the Iosevka source directory.')

    # Output should not be inside the install directory's parent
    if dirs['output'].parent == dirs['install'].parent:
        raise InvalidDirectoryError('The build output directory points to the font installation location. Please use a different directory.')


    dirs['ttf'] = pathlib.Path(f'{dirs['iosevka']}/dist/{dirs['id']}/TTF').resolve()


    return dirs




