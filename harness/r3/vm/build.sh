#!/usr/bin/env bash
# Prepare a private disposable image tree. Only trusted Debian binaries and pinned wheels.
set -euo pipefail
kind=${1:?ifc or fbx}
[[ "$kind" == ifc || "$kind" == fbx ]]
root=$R3_WORK/$kind
[[ ! -e $root ]] || exit 1
mkdir -p "$root"/{bin,dev,sys,proc,run,etc,tmp,job,private,lib64,usr/bin,usr/lib,usr/share}
cp "$R3_TOOLS/usr/bin/busybox" "$root/bin/"
ln -sf busybox "$root/bin/sh"
if [[ $kind == ifc ]]; then
    py=$(python -c 'import sys;print(sys.base_prefix)')
    mkdir -p "$root/opt/py"/{bin,lib}
    cp -L "$py/bin/python3.12" "$root/opt/py/bin/python"
    tar -C "$py/lib" --exclude=site-packages --exclude=__pycache__ -cf - python3.12 | tar -C "$root/opt/py/lib" -xf -
    mkdir -p "$root/opt/wheels"
    tar -C "$ML06_DEPS" --exclude=__pycache__ -cf - ifcopenshell numpy numpy.libs shapely shapely.libs lark isodate dateutil typing_extensions.py | tar -C "$root/opt/wheels" -xf -
    exe=$root/opt/py/bin/python
else
    cp /usr/bin/blender "$root/usr/bin/"
    cp -r /usr/lib/python3.13 "$root/usr/lib/"
    mkdir -p "$root/usr/lib/python3/dist-packages"
    cp -r /usr/lib/python3/dist-packages/numpy "$root/usr/lib/python3/dist-packages/"
    cp -r /usr/share/blender "$root/usr/share/"
    exe=$root/usr/bin/blender
fi
# Copy the loader and resolved system runtime libraries only.
{ ldd "$exe"; find "$root" -name '*.so' -type f -exec ldd {} \; 2>/dev/null; } | awk '/=> \/(lib|usr\/lib)/ {print $3} /^\s*\/lib64\/ld/ {print $1}' | sort -u > "$R3_WORK/$kind.libs"
echo /lib64/ld-linux-x86-64.so.2 >> "$R3_WORK/$kind.libs"
while read -r lib; do
    mkdir -p "$root$(dirname "$lib")"
    cp -L "$lib" "$root$lib"
done < "$R3_WORK/$kind.libs"
chmod -R a+rX "$root"
