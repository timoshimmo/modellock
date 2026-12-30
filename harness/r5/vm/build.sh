#!/usr/bin/env bash
set -euo pipefail
base=harness/r3/vm
mkdir -m700 "${R3_WORK:?}"
for kind in ifc fbx; do
    bash "$base/build.sh" "$kind"
    root="$R3_WORK/$kind"
    gcc -Wall -Werror -static -Os "$base/launch.c" -o "$root/launch"
    cp "$base/init" "$base/entry.py" "$root/"
    cp harness/r5/vm/job.py "$root/importer.py"
    cp harness/r4/blender/author.py "$root/"
    cp -L /lib/x86_64-linux-gnu/libseccomp.so.2 "$root/lib/x86_64-linux-gnu/"
    python -B -m harness.r5.vm.run "$kind"
    chmod 444 "$root"/{inputs/*,pin,entry.py,author.py,importer.py,lib/x86_64-linux-gnu/libseccomp.so.2}
    chmod 755 "$root"/{launch,inputs,init}
    (cd "$root"; find . -print0 | LC_ALL=C sort -z | "$R3_TOOLS/usr/bin/cpio" --null --quiet --owner=0:0 -o -H newc > "$R3_WORK/$kind.img")
done
