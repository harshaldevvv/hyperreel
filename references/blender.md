# Custom Blender shots

`blender/stage.py` covers hero product shots. For a story scene (a desk, a room, many devices), write a script that
`exec`s `blender/kit.py` and uses:

- `phone() laptop() monitor() keyboard() tower()` devices whose screens are tracked automatically
- `rbox() mat() area() point() cam()` building blocks; `cam(name, [(frame, location, target), ...])` animates with depth of field
- `setup_render(res)` EEVEE settings

Render loop and screen tracking: copy the end of `stage.py` (it writes `0001.jpg...` and `track.json`).

Tips: model in metres at real size; one key, one fill, one rim light; keep f-stop 2.8-4 so the product stays sharp;
always render one still and look at it before rendering the animation; EEVEE is enough (about 1-3 s per frame on a mid GPU).
If the Blender MCP server is connected, use it to build and look at the scene interactively.
