#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Run only in a disposable Debian 13 container; /recipe contains this directory.
set -eu
test -f /.dockerenv
test -f /recipe/nautilus-48.3-pin.patch
test ! -e nautilus-48.3
# Requires deb-src trixie and apt-get build-dep nautilus beforehand.
apt-get source nautilus=48.3-2
cd nautilus-48.3
patch -p1 < /recipe/nautilus-48.3-pin.patch
patch -p1 < /recipe/nautilus-48.3-pin-bold.patch
patch -p1 < /recipe/nautilus-48.3-tab-transfer.patch
DEBFULLNAME='Mighty contributors' DEBEMAIL='mighty@localhost' \
    dch --newversion 48.3-2+0mighty3 --distribution trixie \
    'Mighty: add Pin to Top, bold pinned folders and transfer selected items between local tabs.'
EDITOR=true dpkg-source --commit . mighty-pin
dpkg-buildpackage -b -us -uc -j4
dpkg-buildpackage -S -d -us -uc
