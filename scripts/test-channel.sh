#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
export GNUPGHOME="$tmp/gnupg"
mkdir -m 700 "$GNUPGHOME"
trap 'gpgconf --kill gpg-agent || true; rm -rf -- "$tmp"' EXIT
gpg --batch --passphrase '' --pinentry-mode loopback --quick-generate-key 'Disposable Mighty test only' ed25519 sign 1d
fpr=$(gpg --batch --with-colons --list-secret-keys | awk -F: '$1=="fpr"{print $10;exit}')
echo "$fpr" > "$tmp/test-fingerprint"
python3 scripts/build-apt-repository.py --inputs inputs --output "$tmp/site" --fingerprint "$fpr"
python3 scripts/verify-site.py "$tmp/site" "$tmp/test-fingerprint"
mkdir -p "$tmp/lists/partial" "$tmp/cache/archives/partial" "$tmp/empty"
touch "$tmp/status"
echo "deb [arch=amd64 signed-by=$tmp/site/mighty-archive-keyring.gpg] file:$tmp/site trixie main" > "$tmp/local.list"
opts=(-o "Dir::Etc::sourcelist=$tmp/local.list" -o "Dir::Etc::sourceparts=$tmp/empty" -o "Dir::State::lists=$tmp/lists" -o "Dir::State::status=$tmp/status" -o "Dir::Cache=$tmp/cache" -o "Dir::Log=$tmp" -o APT::Update::Error-Mode=any -o "APT::Sandbox::User=$(id -un)")
printf 'Dir::Etc::Parts "%s/empty";\nDir::Etc::main "/dev/null";\n' "$tmp" > "$tmp/apt.conf"
export APT_CONFIG="$tmp/apt.conf"
apt-get "${opts[@]}" update
apt-cache "${opts[@]}" policy nautilus mighty-personal
printf 'tampered' >> "$tmp/site/dists/trixie/main/binary-amd64/Packages"
if python3 scripts/verify-site.py "$tmp/site" "$tmp/test-fingerprint" >/dev/null 2>&1; then exit 1; fi
echo 'Rejected a modified index'
