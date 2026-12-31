#!/bin/sh
# ./build.sh "Final Fantasy VII (USA) (Disc 1).bin"      rebuilds aerith-lives.bin from OpenBIOS and your own disc 1
set -e
cd "$(dirname "$0")"; mkdir -p cache; export PYTHONUTF8=1
python src/openbios_boot.py openbios.bin cache/openbios-boot.bin 6
python src/build.py "$1" cache/openbios-boot.bin aerith-lives.bin
sha256sum aerith-lives.bin
