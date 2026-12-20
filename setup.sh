#!/usr/bin/env bash
set -euo pipefail
[[ ${1:---install-only} == --install-only && $# -le 1 ]] || { echo "Usage: ./setup.sh --install-only"; exit 2; }
[[ $(uname -s) == Linux && $(id -u) != 0 ]] || { echo "Run as the Pi desktop user."; exit 1; }
cd -- "$(dirname -- "$0")"
missing=()
for pkg in python3 python3-gi python3-gi-cairo python3-cairo gir1.2-gtk-3.0 gir1.2-gtklayershell-0.1 wlr-randr; do
    if [[ $(dpkg-query -W -f='${Status}' "$pkg" 2>/dev/null || true) != 'install ok installed' ]]; then missing+=("$pkg"); fi
done
if ((${#missing[@]})); then
    sudo apt-get update
    sudo apt-get install -y "${missing[@]}"
fi
./app --version
echo "Dependencies ready."
