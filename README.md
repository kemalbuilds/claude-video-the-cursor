# the cursor

A 46 second film about a blinking text cursor. With every blink, the world around it changes. The cursor never moves.

I asked Claude Opus 5.6 for a video and said "surprise me". It had the idea and wrote all of this code. I only watched the result and said yes.

![all the worlds](worlds.jpg)

## What is in here

- Everything you see is built by Python scripts in Blender. No downloaded models, no textures, no video generator.
- Everything you hear is made with numpy.
- `src/timeline.py` holds every time in the film. Picture, sound and edit all read it.

| File | What it does |
|---|---|
| `worlds.py` | the 21 small worlds, from the door to the cat |
| `town.py` | the town at night |
| `rig.py` | camera, light and materials |
| `render.py` | renders the frames |
| `sound.py` | makes all the sound |
| `text.py` | the last line |
| `post.py`, `film.py` | glow, colour, grain, and the finished film |
| `verify.py` | measures the finished film |

## Build it

You need a Mac with [Blender 5.2](https://www.blender.org) and ffmpeg.

```
./build.sh rough   # small and quick, only a few frames per world
./build.sh full    # 1080 x 1350, every frame, about 1 hour of rendering
```

You can stop the full build and start it again. Finished frames are kept.

The code was written fast for one film, so it is dense. Start with `timeline.py`.

## Licence

MIT. Take a world, change it, make your own film.
