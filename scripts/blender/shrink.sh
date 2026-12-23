#!/bin/sh
# Stores newly exported models as small integers and gzips them, about a tenth of the size. Run after either Blender script.
cd "$(dirname "$0")/../../public/models" || exit 1
for f in *.glb; do
  [ -e "$f" ] || break
  npx --yes @gltf-transform/cli@4.2.1 quantize "$f" "$f" --quantize-position 14 --quantize-normal 8 > /dev/null || exit 1
  gzip -9nf "$f"
done
du -ch . | tail -1
