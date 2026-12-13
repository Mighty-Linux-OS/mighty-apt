#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage reviewed Nautilus Debian packages and matching source, never the host."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = {'nautilus', 'nautilus-data', 'libnautilus-extension4', 'gir1.2-nautilus-4.0'}

def stage(inputs, packages, target):
    inputs = Path(inputs) / 'mighty-nautilus-pin'
    packages, target = Path(packages).absolute(), Path(target).absolute()
    for directory in (packages, target):
        if directory.resolve() == Path('/') or any(p.is_symlink() for p in (directory, *directory.parents)):
            raise ValueError('Separate staging directories without symlinks required')
    lock = json.loads((ROOT/'defaults/nautilus/pin/lock.json').read_text())
    verified = []
    found = set()
    for name, expected in lock['files'].items():
        if Path(name).name != name:
            raise ValueError('Invalid input filename')
        source = inputs/name
        if source.is_symlink() or not source.is_file():
            raise ValueError('Missing regular Nautilus input: '+name)
        with source.open('rb') as stream:
            actual = hashlib.file_digest(stream, 'sha256').hexdigest()
        if actual != expected:
            raise ValueError('Nautilus input hash mismatch: '+name)
        if name.endswith('.deb'):
            package = subprocess.check_output(['dpkg-deb','-f',str(source),'Package'],text=True).strip()
            version = subprocess.check_output(['dpkg-deb','-f',str(source),'Version'],text=True).strip()
            if package not in PACKAGES or package in found or version != lock['version']:
                raise ValueError('Unexpected Nautilus package/version: '+name)
            found.add(package)
        verified.append(source)
    if found != PACKAGES or not any(p.suffix == '.dsc' for p in verified):
        raise ValueError('Incomplete Nautilus packages/source')
    packages.mkdir(parents=True,exist_ok=True)
    docs = target/'usr/share/doc/mighty-nautilus-pin'
    (docs/'source').mkdir(parents=True,exist_ok=True)
    for source in verified:
        shutil.copyfile(source, (packages if source.suffix == '.deb' else docs/'source')/source.name)
    for name in ('README.md','nautilus-48.3-pin.patch','nautilus-48.3-pin-bold.patch','nautilus-48.3-tab-transfer.patch','build-inside.sh','lock.json'):
        shutil.copyfile(ROOT/'defaults/nautilus/pin'/name, docs/name)
    return lock

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--inputs',type=Path,required=True)
    p.add_argument('--packages',type=Path,required=True)
    p.add_argument('--target',type=Path,required=True)
    a=p.parse_args()
    stage(a.inputs,a.packages,a.target)
