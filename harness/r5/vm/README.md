# E02 · R4 imports in isolated local guests

The [local trial](run.py) extends the [R3 procedure](../../r3/vm/README.md) to the exact [R4 run B](../../r4/runs.json) FX02 native.ifc and model.fbx. A fresh build only accepts the original private generations. No substitute upload or regenerated file. From repository root after the R3 package and tool preparation run the following with R3_TOOLS and ML06_DEPS exported.

```sh
export R5_SOURCE=/tmp/run4b/FX02 R3_WORK=$(mktemp -d)/guests
bash harness/r5/vm/build.sh
python -B -m harness.r5.vm.run > "$R3_WORK/result.json"
```

One simultaneous pair. The new guest job repeats the input hash check, then loads IfcOpenShell or Blender with the R3 guest restrictions. It serializes only a build and digests. The host compares IFC object names, GlobalIds, classes and oriented triangles with the R4 author snapshot. For FBX the reference is the recorded **lossy** Blender readback including both views and shaders. An equality check establishes reproducibility only. The supervisor requires all four boundary denials, comparison of input copies after parsing, bounded output and guest shutdown within 300 seconds. Replay [tests](test_vm5.py) challenge missing shutdown, changed result and duplicate reports.

The [record](evidence.json) covers image, kernel and emulator digests. BIOS and linuxboot_dma were checked separately against R3. Future runs include them in pre/post measurements. The same host builds and runs both guests. A guest process could forge an observation. The R4 authoring stack and Bonsai export ran outside these VMs. No full scanner, hostile model, independently administered storage, aggregate resource enforcement or remote operator was validated. Keep external intake disabled.
