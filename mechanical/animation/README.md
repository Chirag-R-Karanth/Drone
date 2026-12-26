# Custom frame assembly animation

![Exploded-to-assembled animation](assembly.gif)

The animation uses the original STL meshes for the 4 arms, 2 center plates,
2 skids and cover, with the original assembly transforms from
`../v2/frame.scad`. Motor cylinders and the electronics block are the
simplified envelopes defined in that source. This is a fit visualization;
no detailed PCB, cables, battery or propellers are modeled by this CAD.
The assembly sequence is illustrative, not a substitute for installation
instructions or physical interference testing.

- [Full MP4 (8.4 s)](assembly.mp4)
- [Exploded still](exploded.png) · [assembled still](assembled.png)
- [Offline viewer including both assemblies](../viewer/Drone_STL_Viewer.html)

To reproduce the software-rendered, z-buffered animation from the repository
root, install NumPy, Pillow and FFmpeg, then run:

```bash
python -m pip install numpy Pillow
python mechanical/animation/animate.py
```
