#!/usr/bin/env python3

import subprocess
import pathlib
import config
import clean

def build(conf='config.toml'):
    stuff = config.load_config(conf)

    # Step one: copy plans to new plans locations. Make sure source file exists.
    try:
        stuff['plans'].exists()
    except:
        print(f'{stuff['plans']} not found! Exiting program.')
        return

    try:
        newplans = stuff['plans'].copy_into(stuff['iosevka'], preserve_metadata=True)
        newplans.resolve()
    except:
        print('Something went wrong copying the build file! Removing any partial copy, then exiting the program.')
        clean.rmPlans(stuff['iosevka'])
        return

    try:
        subprocess.run(f'npm run build -- ttf::{stuff['id']}', shell=True, cwd=stuff['iosevka'])
    except:
        print('Something went wrong! Cleaning Iosevka directory and removing build file.')
        clean.cleanIosevka(stuff['iosevka'])
        clean.rmPlans(stuff['iosevka'])
        return

    try:
        for outfile in stuff['ttf'].glob('*.ttf'):
            print(f'{outfile}')
            subprocess.run(f'fontforge -script font-patcher {outfile} --complete --mono --outputdir {stuff['output']}', shell=True, cwd=stuff['nfpatcher'])

    except:
        print('i dont fucking know whatever man')
        return

