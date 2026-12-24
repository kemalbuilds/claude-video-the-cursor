#!/bin/zsh
# build.sh rough   small and fast, a few frames per world, to see if it runs
# build.sh full    1080 x 1350, every frame (about 1 hour on an Apple Silicon Mac)
# Needs Blender 5.2 and ffmpeg. Finished frames are kept, so you can stop and start again.
set -e
cd ${0:A:h}/src
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
PY=${BLENDER_PYTHON:-$(ls ${BLENDER:h:h}/Resources/*/python/bin/python3.* | grep -v config | head -1)}
MODE=${1:-rough}; WORK=../work/$MODE; mkdir -p $WORK ../out
WORLDS=(door match candle smoke lighthouse hourglass clock piano record thermo rocket float honey rain tent ufo road bulb books mic cat)
if [[ $MODE == full ]]; then SCALE=100; SAMPLES=40; SIZE=1; TOWN=town; else
  SCALE=25; SAMPLES=8; SIZE=0.25; WORLDS=(${^WORLDS}:0,8,16); TOWN=town:0..420/30; fi
$PY sound.py ../work/sound.wav
$BLENDER -b --factory-startup -P text.py -- $WORK | grep -E 'DONE|Error' 
$BLENDER -b --factory-startup -P render.py -- $WORK $SCALE $SAMPLES 9999999999 $WORLDS $TOWN | grep -E 'BUILD|FRAME|DONE|Error'
$PY film.py $WORK ../out/the-cursor-$MODE.mp4 ../work/sound.wav $SIZE
echo "ready: out/the-cursor-$MODE.mp4"
