#!/usr/bin/env python3

import subprocess
import pathlib
import tomllib
import itertools
import shlex
import config
import clean


class VariantValidationError(Exception):
    pass


def getVariant(file):
    return file.stem.split(sep='-')[1]

# dir: Path object pointing to Iosevka directory
# id: String id from the private-build-plans file
def expectedVariants(dir, id):
    dims = ['widths', 'weights', 'slopes']
    killthis = ['Normal', 'Regular', 'Upright']
    private = pathlib.Path(f'{dir}/private-build-plans.toml')
    default = pathlib.Path(f'{dir}/build-plans.toml')
    data = {}

    with private.open('rb') as p:
        priv = tomllib.load(p)['buildPlans'][id]

    for d in dims:
        if d in priv:
            data[d] = list(priv[d])

    if len(data) < 3:
        with default.open('rb') as x:
            defa = tomllib.load(x)

        for d in dims:
            if d not in data:
                data[d] = list(defa[d])
    
    datasorted = {k: data[k] for k in dims if k in data}
    
    for i,g in enumerate(killthis):
        datasorted[dims[i]] = ['' if m == g else m for m in datasorted[dims[i]]]

    names = (itertools.product(*datasorted.values()))

    variants = ['Regular' if ''.join(j) == '' else ''.join(j) for j in names]
    variants.sort()

    return variants


def expectedFiles(config):
    variants = expectedVariants(config['iosevka'], config['id'])
    files = {}

    files['iosevka'] = {f'{config['id']}-{v}.ttf' for v in variants}
    files['nfoutput'] = {f'{config['family'].replace(' ', '')}NerdFont-{v}.ttf' for v in variants}

    return files


def validateFiles(target, dir):
    actual = {x.name for x in dir.glob('*.ttf')}
    
    if target^actual:
        missing = target-actual
        unexpected = actual-target

        raise VariantValidationError(
            f'Error during file validation in {dir}!\n'
            f'Missing files: {missing}\n'
            f'Unexpected files: {unexpected}\n'
        )

    else:
        print(f'Output files in {dir} match expected output files!')

    return


def copyTTF(src, dest):
    files = (f for f in src.glob('*ttf'))
    for file in files:
        file.copy_into(dest)


def build(config):

    # Step one: copy plans to new plans locations. Make sure source file exists.
    
    if not config['plans'].exists():
        raise FileNotFoundError(f'{config['plans']} not found! Exiting program. Please make sure that you have downloaded or created your private-build-plans.toml, and that the config points to it.')
        

    try:
        newplans = config['plans'].copy_into(config['iosevka'], preserve_metadata=True)
        newplans.resolve() # I don't know if I actually need this but I'll leave it for now.
    except Exception:
        print('Something went wrong copying the build file! Removing any partial copy, then exiting the program.')
        clean.rmPlans(config['iosevka'])
        raise

    target = expectedFiles(config)
    print(target)
    return

    try:
        subprocess.run(shlex.split(f'npm run build -- ttf::{config['id']}'), check=True, cwd=config['iosevka'])
        validateFiles(target['iosevka'], config['ttf'])
    except (Exception, KeyboardInterrupt):
        print('Something went wrong! Cleaning Iosevka directory and removing build file.')
        clean.cleanIosevka(config['iosevka'])
        clean.rmPlans(config['iosevka'])
        raise

    try:
        for outfile in config['ttf'].glob('*.ttf'):
            print(f'{outfile}')
            variant = getVariant(outfile)
            subprocess.run(shlex.split(f'fontforge -script font-patcher {outfile} --complete --mono --name {config['family']} Nerd Font-{variant} --outputdir {config['stage']}'), cwd=config['nfpatcher'], check=True)
        validateFiles(target['nfoutput'], config['stage'])
    except (Exception, KeyboardInterrupt):
        print('Something went wrong! Cleaning up staging folder and Iosevka directory.')
        clean.rmPatchedFiles(config['stage'])
        clean.cleanIosevka(config['iosevka'])
        clean.rmPlans(config['iosevka'])
        raise

    try:
        copyTTF(config['stage'], config['output'])
        validateFiles(target['nfoutput'], config['output'])
    except (Exception, KeyboardInterrupt):
        print('Something went wrong! Cleaning up copied files, staging folder, and Iosevka directory.')
        clean.rmPatchedFiles(config['output'])
        clean.rmPatchedFiles(config['stage'])
        clean.cleanIosevka(config['iosevka'])
        clean.rmPlans(config['iosevka'])
        raise

    print('Build successful! Cleaning up artifacts...')
    clean.rmPatchedFiles(config['stage'])
    clean.cleanIosevka(config['iosevka'])
    clean.rmPlans(config['iosevka'])
    print(f'Artifacts clean! Generated files are in {config['output'}. Run fontbuilder install to install the font.')


