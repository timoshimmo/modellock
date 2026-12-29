#!/usr/bin/env bash
set -euo pipefail
kind=${1:?ifc or fbx}
[[ "$kind" == ifc || "$kind" == fbx ]]
here=$(cd "$(dirname "$0")" && pwd)
root=$R3_WORK/$kind
gcc -Wall -Werror -static -Os "$here/launch.c" -o "$root/launch"
cp "$here/init" "$here/entry.py" "$root/"
chmod 755 "$root/init"
cp "$here/../importers/${kind}_job.py" "$root/importer.py"
cp -L /lib/x86_64-linux-gnu/libseccomp.so.2 "$root/lib/x86_64-linux-gnu/"
chmod 444 "$root/lib/x86_64-linux-gnu/libseccomp.so.2"
python -IBS "$here/stage.py" "$root/inputs" "$kind"
chmod 444 "$root"/{inputs/*,entry.py,importer.py}
chmod 755 "$root"/{launch,inputs}
cd "$root"
find . -print0 | LC_ALL=C sort -z | "$R3_TOOLS/usr/bin/cpio" --null --quiet --owner=0:0 -o -H newc > "$R3_WORK/$kind.img"
