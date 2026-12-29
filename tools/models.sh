#!/bin/bash
# Builds every model, all at once.
blender -b --factory-startup -P blender/apartment.py -- public/models/apartment.glb 2>&1 | grep -E 'BUILT|Error' &
for n in kitchen twist console trunk car shop toaster; do blender -b --factory-startup -P blender/sets.py -- $n public/models/$n.glb 2>&1 | grep -E 'BUILT|Error' & done; wait
