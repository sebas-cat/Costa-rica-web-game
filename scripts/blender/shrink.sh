#!/bin/sh
# Stores the exported models as small integers, about half the size. Run after either Blender script.
cd "$(dirname "$0")/../../public/models" || exit 1
for f in *.glb; do
  npx --yes @gltf-transform/cli@4.2.1 quantize "$f" "$f" --quantize-position 14 --quantize-normal 8 > /dev/null || exit 1
done
du -ch . | tail -1
