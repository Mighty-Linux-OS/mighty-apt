#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Sign a reviewed channel locally. Never publish files or send secrets."""
import argparse
import getpass
import os
from pathlib import Path
import re
import subprocess as sp
import sys

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--key-home', type=Path, required=True, help='Dedicated private directory outside Git')
parser.add_argument('--new-key', action='store_true', help='Create a new passphrase-protected local key only')
parser.add_argument('--output', type=Path, help='New local site outside the key directory')
args=parser.parse_args()
if not sys.stdin.isatty() or not sys.stderr.isatty():
    sys.exit('Use a local interactive terminal.')
if bool(args.output)==args.new_key:
    parser.error('Choose --new-key or --output, separately.')
os.umask(0o077)
home=args.key_home.expanduser().absolute()
if home.resolve()!=home or any((p/'.git').exists() for p in [home,*home.parents]):
    sys.exit('Use a directory outside version control without symlinks.')
if args.new_key:
    home.mkdir(mode=0o700,parents=False,exist_ok=False)
if not home.is_dir() or home.stat().st_uid!=os.getuid() or home.stat().st_mode&0o077:
    sys.exit('A dedicated private directory with mode 0700 is required.')
os.environ['GNUPGHOME']=str(home)
os.environ['GPG_TTY']=os.ttyname(sys.stdin.fileno())
identity=home/'MIGHTY-FINGERPRINT'
try:
    if args.new_key:
        password=getpass.getpass('Nueva contraseña local de firma: ')
        if len(password)<16 or password!=getpass.getpass('Repetí la contraseña: '):
            sys.exit('Usá una frase única de 16 caracteres o más y repetila exactamente.')
        sp.run(['gpg','--batch','--pinentry-mode','loopback','--passphrase-fd','0',
                '--quick-generate-key','Mighty Linux OS Archive (Debian 13)','ed25519','sign','3y'],
               input=(password+'\n').encode(),check=True)
        del password
        listing=sp.check_output(['gpg','--batch','--with-colons','--list-secret-keys'],text=True)
        fp=next(row.split(':')[9] for row in listing.splitlines() if row.startswith('fpr:'))
        identity.write_text(fp+'\n')
        print('Huella pública:',fp)
    else:
        out=args.output.expanduser().absolute()
        if out.resolve()!=out or out.is_relative_to(home) or out.exists():
            sys.exit('Choose a fresh output directory outside the key directory.')
        fp=identity.read_text().strip()
        if not re.fullmatch('[0-9A-F]{40}',fp):
            sys.exit('Invalid fingerprint')
        sp.run([sys.executable,root/'scripts/build-apt-repository.py','--inputs',root/'inputs',
                '--fingerprint',fp,'--output',out],check=True)
        sp.run([sys.executable,root/'scripts/verify-site.py',out,identity],check=True)
        print('Canal local verificado. No se publicó nada.')
finally:
    sp.run(['gpgconf','--kill','gpg-agent'],check=False)
