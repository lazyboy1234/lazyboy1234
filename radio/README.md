# Camp Relay R-03

[![Turn the red field radio around in 3D](radio.webp)](https://lazyboy1234.github.io/radio/)

[Turn it around](https://lazyboy1234.github.io/radio/) · [Download the GLB](https://lazyboy1234.github.io/radio/camp-radio.glb) · [Play Don’t Scream](https://lazyboy1234.github.io/dont-scream-horror/)

You spend the game hunting for three batteries. I wanted to know what they went into. This is a prop study for the game, not a model pulled from it.

The third preset is pushed down. The needle sits just short of the red. Look through the grille and you can see the fabric behind the slots. The battery directions are on the back.

## Take it apart

Import `camp-radio.glb` into any glTF 2.0 compatible 3D viewer or engine. The GLB includes embedded PBR textures and an orthographic camera.

To change the geometry or repaint the dial, edit [camp-radio.py](camp-radio.py). It builds the meshes and paints the labels without external fonts or texture files. Dimensions are in millimetres in the script and metres in the export.

With Python 3.10+ in a virtual environment:

```sh
python3 -m pip install 'Pillow>=10.1'
python3 camp-radio.py
```

The script writes `camp-radio.glb` next to itself.
