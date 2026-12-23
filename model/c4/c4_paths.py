"""Paths for the standalone C4 build. The main campus blend stays untouched."""
from pathlib import Path
import os

SOURCE = Path(__file__).resolve().parent
MODEL = SOURCE.parent
WORK = MODEL.parent / 'output' / 'c4-realism'
OUT = Path(os.environ.get('WHU_C4_OUT', WORK)).resolve()
ASSETS = WORK / 'assets'
OUT.mkdir(parents=True, exist_ok=True)


def device(scene):
    """Use OptiX when available, including in a --factory-startup session."""
    import bpy
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'OPTIX'
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == 'OPTIX'
        gpu = any(d.use for d in prefs.devices)
    except (TypeError, RuntimeError):
        gpu = False
    scene.cycles.device = 'GPU' if gpu else 'CPU'
    print('Cycles device', scene.cycles.device, flush=True)
