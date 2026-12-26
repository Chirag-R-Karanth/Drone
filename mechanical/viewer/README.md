# Offline CAD viewer

[Download Drone_STL_Viewer.html](Drone_STL_Viewer.html) and open it locally in a
modern browser. No installer, network connection, or parent assembly is
required. The viewer embeds the original triangle geometry of both complete
assemblies and seven unique standalone parts, corresponding to
`mechanical/` and `mechanical/v2/`. Source STL files are left unchanged.

![Actual original meshes rendered for comparison](Drone_Assembly_Preview.png)

Rotate, zoom, pan, select a model, switch views, inspect bounding dimensions
and export an STL. WebGL with a software drawing fallback is included.
Embedded positions were compared against the source files; software rendering
logic was exercised, but a full browser test was unavailable.
