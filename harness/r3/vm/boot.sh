#!/usr/bin/env bash
set -euo pipefail
kind=${1:?ifc or fbx}
[[ "$kind" == ifc || "$kind" == fbx ]]
export LD_LIBRARY_PATH=$R3_TOOLS/usr/lib/x86_64-linux-gnu
exec "$R3_TOOLS/usr/bin/qemu-system-x86_64" -machine pc,accel=tcg -cpu max -m 2560 -smp 1 \
 -nodefaults -no-user-config -nic none -display none -monitor none -serial stdio -no-reboot \
 -L "$R3_TOOLS/usr/share/qemu" -bios "$R3_TOOLS/usr/share/seabios/bios-256k.bin" \
 -kernel "$R3_TOOLS"/boot/vmlinuz-*-cloud-amd64 -initrd "$R3_WORK/$kind.img" \
 -append 'console=ttyS0 quiet loglevel=3 panic=1 rdinit=/init'
