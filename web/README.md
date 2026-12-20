# The 3D page

Plain HTML and JavaScript with its own small WebGL2 renderer. Nothing to install and nothing to build. It has to come from a web server, because browsers don't load modules from a plain file:

```
cd web
python3 -m http.server
```

Then open http://localhost:8000.

| File | What it is |
|---|---|
| `index.html` | the page, its styles and the manual |
| `app.js` | views, tabs, measuring, sections, playback |
| `bench.js` | the page with all the parts to make |
| `engine.js` | the renderer |
| `common.js` | finishes and small helpers |
| `cell.js`, `joint.js`, `gripper.js` | what is in each view, its colors, how it comes apart, its notes |
| `shops.js` | where to buy the bought parts, written by `cad/bought.py` |
| `*.json` | the solids, and `run.json`, the recorded run. Written by the scripts in [`cad`](../cad) |
| `made.js`, `made.json`, `made.jpg` | the parts page: what it says, the solids, and still pictures for browsers without WebGL2 |
