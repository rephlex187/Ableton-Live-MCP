# AbletonMCP/handlers/scenes.py
"""Scene lifecycle and properties."""
from __future__ import absolute_import, print_function, unicode_literals

from ..dispatcher import command
from ..live_api_utils import LiveApiError, get_scene, serialize_scene


@command("list_scenes")
def list_scenes(ctx):
    return {
        "scenes": [serialize_scene(s, i) for i, s in enumerate(ctx.song.scenes)]
    }


@command("get_scene_info")
def get_scene_info(ctx, scene_index):
    scene = get_scene(ctx.song, scene_index)
    return serialize_scene(scene, scene_index)


@command("create_scene")
def create_scene(ctx, index=-1):
    ctx.song.create_scene(index)
    new_index = len(ctx.song.scenes) - 1 if index == -1 else index
    return serialize_scene(ctx.song.scenes[new_index], new_index)


@command("delete_scene")
def delete_scene(ctx, scene_index):
    get_scene(ctx.song, scene_index)  # validate index
    ctx.song.delete_scene(scene_index)
    return {"deleted": True, "index": scene_index}


@command("duplicate_scene")
def duplicate_scene(ctx, scene_index):
    get_scene(ctx.song, scene_index)  # validate index
    ctx.song.duplicate_scene(scene_index)
    new_index = scene_index + 1
    return serialize_scene(ctx.song.scenes[new_index], new_index)


@command("fire_scene")
def fire_scene(ctx, scene_index):
    scene = get_scene(ctx.song, scene_index)
    scene.fire()
    return {"fired": True}


@command("set_scene_name")
def set_scene_name(ctx, scene_index, name):
    scene = get_scene(ctx.song, scene_index)
    scene.name = name
    return {"name": scene.name}


@command("set_scene_color")
def set_scene_color(ctx, scene_index, color_index):
    scene = get_scene(ctx.song, scene_index)
    scene.color_index = int(color_index)
    return {"color_index": scene.color_index}


@command("set_scene_tempo")
def set_scene_tempo(ctx, scene_index, tempo, enabled=True):
    # Scenes have a separate `tempo_enabled` boolean; `tempo` itself must
    # always be a valid BPM value (Live rejects a -1 sentinel outright).
    scene = get_scene(ctx.song, scene_index)
    if not enabled:
        scene.tempo_enabled = False
        return {"tempo": scene.tempo, "enabled": False}
    tempo = float(tempo)
    if tempo < 20.0 or tempo > 999.0:
        raise LiveApiError("Tempo {0} out of range (20-999)".format(tempo))
    scene.tempo = tempo
    scene.tempo_enabled = True
    return {"tempo": scene.tempo, "enabled": True}
