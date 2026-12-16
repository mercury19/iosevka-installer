#!/usr/bin/env python3

import pathlib
import subprocess
import config

def rmPlans(dir):
    pathlib.Path(f'{dir}/private-build-plans.toml').unlink(missing_ok=True)

def cleanIosevka(dir):
    subprocess.run('npm run clean', shell=True, cwd=dir)

def rmPatchedFiles(dir):
    for file in dir.glob('*.ttf'):
        file.unlink(missing_ok=True)
