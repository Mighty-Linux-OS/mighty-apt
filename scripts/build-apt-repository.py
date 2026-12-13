#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Create a signed Mighty APT repository from the reviewed Nautilus inputs."""
import argparse, hashlib
import gzip
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from importlib.util import module_from_spec, spec_from_file_location


ROOT=Path(__file__).resolve().parents[1]

def index_repository(inputs, site, staging):
    spec = spec_from_file_location('stage_nautilus', Path(__file__).with_name('stage-nautilus-pin.py'))
    stager = module_from_spec(spec)
    spec.loader.exec_module(stager)
    pool = site / 'pool/main/n/nautilus'
    stager.stage(inputs, pool, staging)
    sources = staging / 'usr/share/doc/mighty-nautilus-pin/source'
    for file in sources.iterdir():
        shutil.copyfile(file, pool / file.name)

    apps = site / 'pool/main/m/mighty'
    apps.mkdir(parents=True)
    for line in (ROOT/'apps.sha256').read_text().splitlines():
        digest,name=line.split()
        f=inputs/'apps'/name
        if Path(name).name!=name or f.is_symlink() or hashlib.sha256(f.read_bytes()).hexdigest()!=digest:
            raise ValueError('Unreviewed application input')
        shutil.copyfile(f,apps/name)
    suite = site / 'dists/trixie'
    for command, relative in (
        ('packages', 'main/binary-amd64/Packages'),
        ('sources', 'main/source/Sources'),
    ):
        index = suite / relative
        index.parent.mkdir(parents=True, exist_ok=True)
        data = subprocess.check_output(['apt-ftparchive', command, 'pool/main'], cwd=site)
        if not data.strip():
            raise ValueError(f'Empty APT {command} index')
        index.write_bytes(data)
        index.with_suffix('.gz').write_bytes(gzip.compress(data, mtime=0))

    fields = {
        'Origin': 'Mighty', 'Label': 'Mighty', 'Suite': 'trixie', 'Codename': 'trixie',
        'Architectures': 'amd64', 'Components': 'main',
        'Description': 'Mighty packages for Debian 13',
    }
    settings = [arg for key, value in fields.items()
                for arg in ('-o', f'APT::FTPArchive::Release::{key}={value}')]
    release = suite / 'Release'
    release.write_bytes(subprocess.check_output(
        ['apt-ftparchive', *settings, 'release', 'dists/trixie'], cwd=site))
    return release


def build(inputs, output, fingerprint):
    if not re.fullmatch(r'[0-9a-fA-F]{40}', fingerprint):
        raise ValueError('Expected the full 40-character OpenPGP fingerprint')
    output = output.absolute()
    if output.exists() or output.is_symlink():
        raise ValueError('Choose a new output directory')
    if any(parent.is_symlink() for parent in output.parents):
        raise ValueError('Output parents must not be symlinks')
    output.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix='.mighty-apt-', dir=output.parent) as temp:
        work = Path(temp)
        site = work / 'site'
        release = index_repository(inputs, site, work / 'staged')
        suite = release.parent

        keyring = site / 'mighty-archive-keyring.gpg'
        key = subprocess.check_output(['gpg', '--batch', '--export-options', 'export-minimal',
                                       '--export', fingerprint])
        if not key:
            raise ValueError('The specified public signing key is unavailable')
        keyring.write_bytes(key)
        gpg = ['gpg', '--batch', '--local-user', fingerprint]
        inline = suite / 'InRelease'
        detached = suite / 'Release.gpg'
        subprocess.run([*gpg, '--output', str(inline), '--clearsign', str(release)],
                       check=True)
        subprocess.run([*gpg, '--armor', '--output', str(detached), '--detach-sign', str(release)],
                       check=True)
        subprocess.run(['gpgv', '--keyring', str(keyring), str(inline)], check=True)
        subprocess.run(['gpgv', '--keyring', str(keyring), str(detached), str(release)], check=True)
        (site / '.nojekyll').touch()
        site.rename(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, required=True,
                        help='Directory containing the mighty-nautilus-pin input folder')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--fingerprint', required=True)
    args = parser.parse_args()
    build(args.inputs, args.output, args.fingerprint)
