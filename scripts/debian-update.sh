#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Run only in the disposable Debian 13 build container.
set -euo pipefail
test -f /.dockerenv
cd /tmp
export DEBIAN_FRONTEND=noninteractive
sed -i 's/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/debian.sources
apt-get -o APT::Update::Error-Mode=any update
apt-get install -y --no-install-recommends python3 dpkg-dev ca-certificates
current=$(python3 -c "import json;print(json.load(open('/recipe/lock.json'))['debian_source_version'])")
candidate=$(apt-cache policy nautilus | awk '/Candidate:/{print $2}')
dpkg --validate-version "$candidate"
printf 'Nautilus Debian %s, Mighty base %s\n' "$candidate" "$current"
if dpkg --compare-versions "$candidate" le "$current"; then exit 0; fi
apt-get build-dep -y --no-install-recommends nautilus
apt-get install -y --no-install-recommends devscripts quilt fakeroot build-essential
mkdir /tmp/rebuild
cd /tmp/rebuild
apt-get source "nautilus=$candidate"
cd nautilus-*/
base=$(dpkg-parsechangelog -S Version)
dpkg --compare-versions "$base" gt "$current"
for patch in pin pin-bold tab-transfer; do
    patch --batch --forward --fuzz=0 -p1 < "/recipe/nautilus-48.3-$patch.patch"
done
export DEBFULLNAME='Mighty contributors' DEBEMAIL='mighty@localhost'
dch --newversion "$base+0mighty1" --distribution trixie 'Reapply reviewed Mighty patches to the new Debian source.'
EDITOR=true dpkg-source --commit . mighty-pin
dpkg-buildpackage -b -us -uc -j2
dpkg-buildpackage -S -d -us -uc
cd ..
for file in nautilus_*_amd64.deb nautilus-data_*_all.deb libnautilus-extension4_*_amd64.deb gir1.2-nautilus-4.0_*_amd64.deb; do
  test "$(dpkg-deb -f "$file" Version)" = "$base+0mighty1"
  cp "$file" /result/
done
cp nautilus_*.orig.tar.* nautilus_*+0mighty1.debian.tar.* nautilus_*+0mighty1.dsc /result/
cd /result
sha256sum * > SHA256SUMS
