# Tsukimi2

Tsukimi is a ghost whose head faces backward. The crescent on the back of her sailor collar faces the same way as her eyes. Her red scarf, knees, and shoes point the other way.

![Tsukimi from the face side, in profile, and from the scarf side](三视图.png)

## Explore the model

[Download the offline viewer](https://github.com/mrchaofan/Tsukimi2/raw/refs/heads/main/index.html) and open the saved HTML file in a WebGL 2 browser. The file contains the model, its textures, the reference, and Three.js. No server is required.

Drag to orbit, scroll to zoom, and right-drag to pan. Press **1–4** for the front, side, back, and face views. Use the top-right controls to compare the reference, toggle clay shading, rotate automatically, or reset the camera.

| File | Contents |
| --- | --- |
| [Tsukimi.blend](Tsukimi.blend) | Editable Blender 5.2 scene with four packed textures, studio lighting, and seven cameras |
| [Tsukimi.glb](Tsukimi.glb) | Portable glTF 2.0 model with 96 parts and 1,005,478 triangles |
| [Portrait](肖像.png) | Close-up of the bob, gold pins, and crescent collar |
| [Reference](参考图.png) · [Comparison](对比图.png) | Original design alongside the clay and shaded renders |
| [Model notes in Chinese](模型说明.md) | Measurements, design decisions, and validation results |
| [First modeling session](trajectory/README.md) | Searchable offline timeline, tool calls, results, and 45 images |

The model is a static, unrigged character at a display height of approximately 1.62 m. The covered anatomy is partial. In Blender the face points toward −Y and the body toward +Y. The GLB uses Y-up, with the face toward +Z.

## Project files

The [modeling scripts](work/) include the fitted head, hair, clothing, limbs, scene assembly, and export checks. The [portrait fitting skill](.agents/skills/blender-portrait-fit/SKILL.md) documents the fitting workflow. The [viewer sources](work/viewer/) include the controls, HTML template, and bundled JavaScript.

To regenerate the standalone viewer from the checked-in GLB and reference image, run this command from the project root.

```sh
python3 work/viewer/build.py
```

After editing the viewer JavaScript, run `npm ci` and `npm run bundle` in `work/viewer` before rebuilding the HTML.

## Credits

The head was adapted from the realistic animation mesh in Blender Studio’s [Human Base Meshes 1.4.1](https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip) (CC0). An [additional oblique view](work/oblique.png) generated with GPT Image helped check the face and hair. The viewer uses [Three.js](work/viewer/three.LICENSE.txt) under the MIT license.
