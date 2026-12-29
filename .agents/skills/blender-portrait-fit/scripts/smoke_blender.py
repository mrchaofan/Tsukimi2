"""Blender integration test with known synthetic projections, no scene saves.

Use a fresh background process and the official 1.4.1 .blend as documented in
references/refinement.md. The artificial region and samples below are NOT
production landmarks, camera calibration, visibility checks or human tolerances.
"""
import json
from math import cos, radians, sin
from pathlib import Path
import sys

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from blender_controls import ShapeControls
from inspect_base import geometry, REFERENCE
from refine import refine, view_weights
from test_references import fixture


def check(value, message):
    if not value:
        raise RuntimeError(message)


def main(bundle):
    check(bpy.app.background and not bpy.data.filepath, "Start in a fresh factory background process")
    name = "GEO-head_sculpting_realistic"
    with bpy.data.libraries.load(str(bundle), link=False) as (src, dst):
        check(name in src.objects, "Use the official Human Base Meshes 1.4.1 file")
        dst.objects = [name]
    obj = dst.objects[0]
    signature = geometry(obj.data)
    check((signature["topology_sha256"], signature["positions_sha256"]) ==
          REFERENCE["realistic_sculpting"], "Unexpected source geometry")
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    check(not obj.data.shape_keys, "Expected a clean sculpting cage")
    key = "synthetic.jaw"
    obj.shape_key_add(name="Basis", from_mix=False)
    edit = obj.shape_key_add(name=key, from_mix=False)
    edit.value = 0.0
    edit.slider_min = -1.0
    for vertex in edit.data:
        x, y, z = vertex.co
        # Compact smooth support on this particular cage for the numerical test.
        r2 = (x/.055)**2 + ((y+.143)/.048)**2 + ((z-.187)/.033)**2
        w = max(0.0, 1.0-r2)**2
        vertex.co.z -= .007*w
        vertex.co.y -= .003*w
    controls = ShapeControls(obj, [key])
    neutral = controls.vertices()
    known = 0.625
    controls.apply({key:known})
    target = controls.vertices()
    controls.apply({key:0.0})
    # Only the synthetic oracle uses ground truth to mark moving samples.
    moving = np.linalg.norm(target-neutral, axis=1) > .0003
    protected = neutral[:, 2] > neutral[:, 2].max()-.04
    check(moving.sum() > 10 and protected.sum() > 10, "Insufficient synthetic samples")

    d = fixture()
    d["views"][0]["origin"] = "original"
    d["views"][1]["origin"] = "supplement"
    cameras = {}
    for view in d["views"]:
        yaw = radians(view["camera"]["yaw"])
        cameras[view["id"]] = 1200*np.array([[cos(yaw), sin(yaw), 0], [0, 0, -1]])
    reference = {v: target[moving] @ m.T for v, m in cameras.items()}

    def run(reg):
        obs = {v["id"]: dict(part="jaw", sigma=1, group=v["id"]) for v in reg["views"]}
        weights = view_weights(reg, obs)
        plan = dict(parts=["jaw"], terms={
            v:dict(view=v, part="jaw", source=v+".projection", weight=w, tol=1e-5)
            for v, w in weights.items()}, controls={
            key:dict(min=-1, max=1, step=.5, targets=sorted(weights))},
            gates=["fixed_crown", "cap"], levels=6, max_trials=40, max_updates=10, seconds=30)
        raw = {}

        def measure(event):
            xyz = controls.vertices()
            check(xyz.shape == neutral.shape, "Changed evaluated topology")
            projected = {v: xyz[moving] @ m.T for v, m in cameras.items()}
            shift = np.linalg.norm(xyz[protected]-neutral[protected], axis=1).max()
            travel = np.linalg.norm(xyz-neutral, axis=1).max()
            raw[event] = projected, shift, travel
            errors = {v:float(np.linalg.norm(q-reference[v], axis=1).mean())
                      for v, q in projected.items()}
            return dict(errors=errors, gates={
                "fixed_crown":"PASS" if shift < 1e-6 else "FAIL",
                "cap":"PASS" if travel <= 1.25*np.linalg.norm(target-neutral, axis=1).max() else "FAIL"},
                evidence=event)
        result = refine(reg, plan, controls, measure)
        check(len(raw) == len(result["events"]), "Missing event")
        check(result["status"] == "TARGETS_MET" and controls.snapshot()[key] == known,
              "Failed to recover known control")
        check(any(e["reason"] == "gate" for e in result["events"]), "Expected a rejected overshoot")
        check(np.allclose(controls.vertices(), target, rtol=0, atol=1e-7), "Failed to restore best mesh")
        return result

    first = run(d)
    controls.apply({key:0.0})
    d["views"][0]["origin"], d["views"][1]["origin"] = "supplement", "original"
    d["views"].reverse()
    d["files"][0]["regions"].reverse()
    check(first == run(d), "Reference provenance or order affected the result")
    print(json.dumps(dict(status="PASS", cage=signature["vertices"], evaluated=len(neutral),
                          samples=int(moving.sum()), trials=first["trials"], updates=first["updates"],
                          baseline_error_px=first["events"][0]["total"],
                          final_error_px=first["best"]["total"], recovered=controls.snapshot(),
                          same_after_label_swap=True), allow_nan=False))


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--")+1]).expanduser().resolve(strict=True))
