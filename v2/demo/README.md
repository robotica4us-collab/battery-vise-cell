# DX6 V2 · Whole-cell demonstration

Follow the gold 4 × 6 × 1.5 in blank from the right tray to the left tray. The two drives, one spindle gripper and the center shoe handle both orientations. The single spindle alternates between handling, cutting and chip clearing. Vise 02 can hold the first piece while the next piece enters vise 01.

## Watch or inspect the model

- [DX6-V2-Cell-Compact.mp4](DX6-V2-Cell-Compact.mp4) is a 1 min 51 s captioned tour with synthesized audio and 11 chapters. Download the raw file if the repository viewer shows only a file listing.
- [DX6-V2-Interactive.html](DX6-V2-Interactive.html) contains the CAD meshes, simulation and viewer. Download the file and open it in a browser with JavaScript enabled. It runs offline. WebGL 2 gives the smoothest motion. A slower software renderer handles systems where WebGL fails to initialize.
- [DX6-V2-Demo-Source.zip](DX6-V2-Demo-Source.zip) includes both STEP studies, the fixture meshes, simulation data, the viewer and the movie renderer. Use the build instructions below if you want to modify it.

| Movie time | What to watch |
| --- | --- |
| 0:04 | The gripper parks the cap on the neighboring stack and picks the gold blank. |
| 0:12 | The blank passes over the splash wall. The gripper seats it in vise 01. |
| 0:26 | An example pass exposes the pocket. A separate spindle fan clears the work area. |
| 0:36 | The pads close before the first vise opens. |
| 0:44 | The shoe turns the part through 180°. The pads turn with it while the spindle stays oriented. |
| 0:50 | The inverted work enters vise 02. Watch the gripper return to load the next blank in vise 01. |
| 1:04 | The cutter finishes the opposite face of the gold part. |
| 1:11 | The gripper opens the receiving stack, unloads vise 02 and replaces the cap. |
| 1:24 | The film jumps ahead to the final stack. Both trays change at a stop. |
| 1:35 | In a separate service illustration, a two-stripe pack replaces the three-stripe pack on vise 01. |

## Explore the 3D playback

Choose **Guided demo** for the film's 29 shots or **12-part run** to follow all parts without the film's time jumps. Select **Play**. The batch starts at 10× and has 39 jump points. Choose **Flip 1**, pause and select **Flip shoe**. Drag to orbit, pinch or scroll to zoom and Shift-drag to pan. Use the arrow keys outside the controls for small time steps. Double-click the model or press R to return to the automatic camera. The last two attended tray exchanges intentionally return the counters to twelve blanks and zero finished parts.

Choose **Battery swap** to replay the service concept over 13 seconds. The two stops retract, the slide travels 11 mm and the supported cassette rises 80 mm. The operator and support are omitted. The drive must be inhibited and the pack contacts isolated during handling. The animation assumes the proposed diagnostics reserve remains available. It does not demonstrate electrical continuity, a rated lock, safe disconnection under load or automatic battery handling.

## What the simulation establishes

The model combines the [project's table, fixture meshes and recorded simulation](https://github.com/robotica4us-collab/battery-vise-cell/tree/7d21376c7bde6813bd79a73da0929d712b976de9/web) with two copies of the [Rev J installed drive](https://github.com/robotica4us-collab/battery-vise-cell/tree/e63e89bb12e9fb3d1110df2abdaaaf2a4bf13904/v2/phase-10/cad) and the [Rev K four-inch gripper](https://github.com/robotica4us-collab/battery-vise-cell/tree/e63e89bb12e9fb3d1110df2abdaaaf2a4bf13904/v2/phase-11/cad). The table stays fixed in the image reference frame. Spindle motion represents relative travel. The upper spindle, table supports, markings, tool substitutions and battery service motion are illustrative. The enclosure is omitted except for simplified window references during tray changes.

The project simulation lasts 38 min 21.74 s at 1×. Its example cuts switch the workpiece mesh at the end of a pass. This timing cannot predict throughput on 30-minute production jobs. The viewer contains no control link, machine instructions or live telemetry.

The replay checks tracked 12 distinct pieces into the finished tray, 12 turnovers, grip state, tray reset and the order of the illustrated battery motions. The software tests cover model state, controls, software rendering and offscreen shader compilation. They do not establish machine fit, collisions, clamp force, cutting performance or safe unattended operation. First measure the true minimum clearance to the closed door across table travel. The working assumption is under six inches. Verify the lock, isolation, hold-up energy and work retention on a bench before any attended machine trials.

## Rebuild from the source archive

Extract the archive and enter the demo directory next to phase-10 and phase-11. Keep the relative folder structure. The supplied input/LICENSE covers the original project assets. Use a clean work directory for generated intermediate files.

The build used Linux, Python with CadQuery 2.7.0, cadquery-ocp 7.8.1.1.post1, NumPy 2.3.5, Pillow 13.0.0 and SciPy 1.17.0, and Node.js 18 or newer. The viewer build uses only CadQuery, NumPy and Node.js. The optional shader check requires Mesa EGL and OpenGL ES 3.

```bash
mkdir -p dist work
python src/parts.py
python src/geom.py
node src/story.js
python src/pack.py
python src/viewer.py
node src/test.js
node src/check-player.js
python src/check_gl.py
```

The movie needs g++ with OpenMP, Bash and FFmpeg with libx264 and ffprobe. Adjust the font paths in src/titles.py for Inter Regular and Bold, DM Mono Regular and Space Grotesk Bold. The audio is synthesized in src/sound.py. The scripts below write to dist. The first render can take several minutes.

```bash
bash src/render.sh
python src/sound.py
python src/chapters.py
bash src/finish.sh
bash src/mobile.sh
bash src/compact.sh
bash src/preview.sh
```

The timeline in src/story.js controls the guided tour. The pose sampler in src/pose.js feeds both renderers. If you change the shot count or duration, update the title overlays, chapter assignments, preview timings and test expectations to match.
