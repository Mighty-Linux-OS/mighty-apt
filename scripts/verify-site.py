#!/usr/bin/env python3
"""Offline release gate. Only publish the signed files corresponding to approved inputs."""
import hashlib, json, pathlib, subprocess, sys, gzip, tempfile
from pathlib import Path
def require(ok):
    if not ok: raise SystemExit("Unexpected signature, metadata, layout or package")
def digest(f): return hashlib.sha256(f.read_bytes()).hexdigest()
root=Path(__file__).resolve().parents[1]
site=Path(sys.argv[1]).resolve()
fingerprint=Path(sys.argv[2]).read_text().strip()
key=site/'mighty-archive-keyring.gpg'
suite=site/'dists/trixie'
with tempfile.TemporaryDirectory() as tmp:
    for args in [['InRelease'],['Release.gpg','Release']]:
        result=subprocess.check_output(['gpgv','--homedir',tmp,'--status-fd','1','--keyring',str(key),*[str(suite/f) for f in args]],text=True)
        require('[GNUPG:] VALIDSIG '+fingerprint+' ' in result)
    clear=Path(tmp)/'verified'
    subprocess.run(['gpgv','--homedir',tmp,'--keyring',str(key),'--output',str(clear),str(suite/'InRelease')],check=True)
    require(clear.read_bytes()==(suite/'Release').read_bytes())
allowed={site/'.nojekyll',key,suite/'InRelease',suite/'Release.gpg',suite/'Release'}
release=(suite/'Release').read_text()
require('Codename: trixie\n' in release)
pool={site/'pool/main/n/nautilus'/n:h for n,h in json.loads((root/'defaults/nautilus/pin/lock.json').read_text())['files'].items()}
for line in (root/'apps.sha256').read_text().splitlines():
    h,n=line.split()
    require(Path(n).name==n)
    pool[site/'pool/main/m/mighty'/n]=h
for f,h in pool.items():
    require(digest(f)==h)
    allowed.add(f)
for target in ['main/binary-amd64/Packages','main/source/Sources']:
    p=suite/target
    require(gzip.decompress(p.with_suffix('.gz').read_bytes())==p.read_bytes())
    for suffix in ['','.gz']:
        f=suite/(target+suffix)
        require(any(l.split()==[digest(f),str(f.stat().st_size),target+suffix] for l in release.splitlines()))
        allowed.add(f)
packages=(suite/'main/binary-amd64/Packages').read_text().strip().split('\n\n')
listed={}
for paragraph in packages:
    fields=dict(l.split(': ',1) for l in paragraph.splitlines() if ': ' in l and not l.startswith(' '))
    listed[site/fields['Filename']]=fields['SHA256']
require(listed=={p:h for p,h in pool.items() if p.suffix=='.deb'})
require(not any(p.is_symlink() for p in site.rglob('*')))
require({p for p in site.rglob('*') if p.is_file()}==allowed)
print('Verified both signatures, indices and',len(listed),'binary packages')
