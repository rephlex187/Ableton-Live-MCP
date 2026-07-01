"""Lightweight fakes standing in for Ableton Live's Object Model (LOM).

These implement just enough of the real attribute/method surface that
AbletonMCP_Remote_Script's handlers touch, so handler logic can be unit
tested without a running Ableton Live instance.
"""
from __future__ import annotations


class FakeParameter:
    def __init__(self, value=0.0, min=0.0, max=1.0, name="Parameter",
                 is_quantized=False, value_items=None):
        self.value = value
        self.min = min
        self.max = max
        self.name = name
        self.is_quantized = is_quantized
        self._value_items = value_items or []

    @property
    def value_items(self):
        # Real Live raises (not AttributeError) when reading value_items on
        # a non-quantized parameter -- mirrored here so tests catch code
        # that relies on getattr(..., default) to guard against it.
        if not self.is_quantized:
            raise RuntimeError("Only quantized parameters have value items")
        return self._value_items


class FakeMixerDevice:
    def __init__(self, num_sends=0, with_crossfader=False):
        self.volume = FakeParameter(value=0.85, min=0.0, max=1.0, name="Volume")
        self.panning = FakeParameter(value=0.0, min=-1.0, max=1.0, name="Pan")
        self.sends = [FakeParameter(value=0.0, min=0.0, max=1.0, name=f"Send {i}")
                      for i in range(num_sends)]
        self.crossfade_assign = 1  # 1 == "None"
        if with_crossfader:
            self.crossfader = FakeParameter(value=0.0, min=-1.0, max=1.0, name="Crossfader")


class FakeAutomationEnvelope:
    def __init__(self):
        self.points = []
        self.cleared = False

    def create_event(self, event):
        # Real Live: takes a single Live.Envelope.EnvelopeEvent object
        # (with .time/.value attributes), not two plain floats.
        self.points.append((event.time, event.value))

    def delete_events_in_range(self, from_time, to_time):
        self.cleared = True
        self.points = [
            (t, v) for (t, v) in self.points if not (from_time <= t <= to_time)
        ]


class FakeNote:
    def __init__(self, pitch, start_time, duration, velocity, mute, probability=1.0):
        self.pitch = pitch
        self.start_time = start_time
        self.duration = duration
        self.velocity = velocity
        self.mute = mute
        self.probability = probability


class FakeClip:
    def __init__(self, name="Clip", length=4.0, is_midi_clip=True, start_time=0.0):
        self.name = name
        self.length = length
        self.is_playing = False
        self.is_recording = False
        self.is_audio_clip = not is_midi_clip
        self.is_midi_clip = is_midi_clip
        self.looping = True
        self.loop_start = 0.0
        self.loop_end = length
        self.start_marker = 0.0
        self.end_marker = length
        self.muted = False
        self.color = None
        self.color_index = 0
        self.signature_numerator = 4
        self.signature_denominator = 4
        self.start_time = start_time

        self._notes = []
        self._envelopes = {}
        self.quantize_calls = []

    # --- legacy tuple-based note API ---
    def set_notes(self, notes):
        self._notes = [FakeNote(*n) for n in notes]

    def get_notes(self, from_time, from_pitch, time_span, pitch_span):
        return [
            (n.pitch, n.start_time, n.duration, n.velocity, n.mute)
            for n in self._notes
        ]

    def remove_notes(self, from_time, from_pitch, time_span, pitch_span):
        self._notes = []

    # --- Live 11+ extended note API ---
    def add_new_notes(self, notes):
        for n in notes:
            self._notes.append(FakeNote(
                n["pitch"], n["start_time"], n["duration"], n["velocity"],
                n["mute"], n.get("probability", 1.0)))

    def get_notes_extended(self, from_pitch, pitch_span, from_time, time_span):
        return list(self._notes)

    def remove_notes_extended(self, from_pitch, pitch_span, from_time, time_span):
        self._notes = []

    def quantize(self, quantization, amount):
        self.quantize_calls.append((quantization, amount))

    def automation_envelope(self, parameter):
        # Real Live: a getter that only returns an envelope if one already
        # exists (e.g. drawn in via the UI) -- it does not create one.
        return self._envelopes.get(parameter.name)

    def create_automation_envelope(self, parameter):
        # Real Live: the actual creation call.
        if parameter.name not in self._envelopes:
            self._envelopes[parameter.name] = FakeAutomationEnvelope()
        return self._envelopes[parameter.name]


class FakeClipSlot:
    def __init__(self, clip=None, has_stop_button=True):
        self.clip = clip
        self.has_clip = clip is not None
        self.has_stop_button = has_stop_button
        self.fired = False
        self.stopped = False
        self.deleted = False

    def create_clip(self, length):
        self.clip = FakeClip(name="{0} Bar Clip".format(int(length)), length=length)
        self.has_clip = True

    def delete_clip(self):
        self.clip = None
        self.has_clip = False
        self.deleted = True

    def fire(self):
        self.fired = True

    def stop(self):
        self.stopped = True

    def duplicate_clip_to(self, target_slot):
        target_slot.clip = FakeClip(name=self.clip.name, length=self.clip.length)
        target_slot.has_clip = True


class FakeDrumPad:
    def __init__(self, note, name, chains=None):
        self.note = note
        self.name = name
        self.mute = False
        self.solo = False
        self.chains = chains or []


class FakeChain:
    def __init__(self, name="Chain", devices=None):
        self.name = name
        self.mute = False
        self.solo = False
        self.devices = devices or []


class FakeDevice:
    def __init__(self, name="Device", class_name="PluginDevice",
                 class_display_name="Instrument", parameters=None,
                 can_have_chains=False, can_have_drum_pads=False,
                 chains=None, drum_pads=None):
        self.name = name
        self.class_name = class_name
        self.class_display_name = class_display_name
        self.is_active = True
        self.can_have_chains = can_have_chains
        self.can_have_drum_pads = can_have_drum_pads
        self.parameters = parameters or [FakeParameter(name="Device On")]
        self.chains = chains or []
        self.drum_pads = drum_pads or []


class FakeRoutingType:
    def __init__(self, display_name):
        self.display_name = display_name


class FakeTrack:
    def __init__(self, name="Track", num_clip_slots=4, has_midi_input=True,
                 num_sends=0, is_foldable=False, can_be_armed=True,
                 supports_mute_solo=True):
        self.name = name
        self.color_index = 0
        self._supports_mute_solo = supports_mute_solo
        self._mute = False
        self._solo = False
        self.arm = False
        self.can_be_armed = can_be_armed
        self.has_audio_input = not has_midi_input
        self.has_midi_input = has_midi_input
        self.current_monitoring_state = 1
        self.is_foldable = is_foldable
        self._fold_state = False

        self.mixer_device = FakeMixerDevice(num_sends=num_sends)
        self.clip_slots = [FakeClipSlot() for _ in range(num_clip_slots)]
        self.devices = []
        self.arrangement_clips = []

        self.input_routing_type = FakeRoutingType("Ext. In")
        self.output_routing_type = FakeRoutingType("Master")
        self.input_routing_channel = FakeRoutingType("1")
        self.output_routing_channel = FakeRoutingType("1/2")
        self.available_input_routing_types = [FakeRoutingType("Ext. In"), FakeRoutingType("No Input")]
        self.available_output_routing_types = [FakeRoutingType("Master"), FakeRoutingType("Sends Only")]
        self.available_input_routing_channels = [FakeRoutingType("1"), FakeRoutingType("2")]
        self.available_output_routing_channels = [FakeRoutingType("1/2"), FakeRoutingType("3/4")]

        self.deleted_devices = []

    @property
    def mute(self):
        # The master track has no mute/solo property at all in real Live --
        # accessing it raises, rather than being merely absent -- mirrored
        # here so tests catch code that relies on getattr(..., default).
        if not self._supports_mute_solo:
            raise RuntimeError("Main track has no 'mute' property!")
        return self._mute

    @mute.setter
    def mute(self, value):
        if not self._supports_mute_solo:
            raise RuntimeError("Main track has no 'mute' property!")
        self._mute = value

    @property
    def solo(self):
        if not self._supports_mute_solo:
            raise RuntimeError("Main track has no 'solo' property!")
        return self._solo

    @solo.setter
    def solo(self, value):
        if not self._supports_mute_solo:
            raise RuntimeError("Main track has no 'solo' property!")
        self._solo = value

    @property
    def fold_state(self):
        # Real Live raises (not AttributeError) when reading fold_state on a
        # track that isn't foldable -- mirrored here so tests catch code that
        # relies on getattr(..., default) to guard against it.
        if not self.is_foldable:
            raise RuntimeError("This Track can not be collapsed")
        return self._fold_state

    @fold_state.setter
    def fold_state(self, value):
        if not self.is_foldable:
            raise RuntimeError("This Track can not be collapsed")
        self._fold_state = value

    def delete_device(self, index):
        self.deleted_devices.append(index)
        del self.devices[index]

    def delete_clip(self, clip):
        self.arrangement_clips.remove(clip)

    def duplicate_clip_to_arrangement(self, clip, time):
        # Lives on Track in real Live, not Song.
        new_clip = FakeClip(name=clip.name, length=clip.length, start_time=time)
        self.arrangement_clips.append(new_clip)


class FakeMasterTrack(FakeTrack):
    def __init__(self):
        super().__init__(name="Master", num_clip_slots=0, has_midi_input=False,
                          can_be_armed=False, supports_mute_solo=False)
        self.mixer_device = FakeMixerDevice(with_crossfader=True)


class FakeScene:
    def __init__(self, name="Scene", tempo=-1.0):
        self.name = name
        self.color = None
        self.color_index = 0
        self.is_empty = True
        self.tempo = tempo
        self.tempo_enabled = False
        self.is_triggered = False
        self.fired = False

    def fire(self):
        self.fired = True


class FakeCuePoint:
    def __init__(self, name, time):
        self.name = name
        self.time = time
        self.jumped = False

    def jump(self):
        self.jumped = True


class FakeSongView:
    def __init__(self):
        self.selected_track = None
        self.detail_clip = None
        self.selected_device = None

    def select_device(self, device):
        self.selected_device = device


class FakeSong:
    def __init__(self, num_tracks=2, num_return_tracks=1, num_scenes=2):
        self.tracks = [FakeTrack(name="Track {0}".format(i)) for i in range(num_tracks)]
        self.return_tracks = [
            FakeTrack(name="Return {0}".format(chr(65 + i)), num_clip_slots=0)
            for i in range(num_return_tracks)
        ]
        self.master_track = FakeMasterTrack()
        self.scenes = [FakeScene(name="Scene {0}".format(i)) for i in range(num_scenes)]
        self.view = FakeSongView()

        self.tempo = 120.0
        self.signature_numerator = 4
        self.signature_denominator = 4
        self.metronome = False
        self.clip_trigger_quantization = 4

        self.is_playing = False
        self.current_song_time = 0.0
        self.loop = False
        self.loop_start = 0.0
        self.loop_length = 4.0
        self.overdub = False
        self.punch_in = False
        self.punch_out = False
        self.session_record = False
        self.session_record_status = 0

        self.can_undo = True
        self.can_redo = False
        self._undo_called = False
        self._redo_called = False

        self.cue_points = [FakeCuePoint("Verse", 0.0), FakeCuePoint("Chorus", 16.0)]

    def create_midi_track(self, index):
        track = FakeTrack(name="MIDI Track")
        if index == -1:
            self.tracks.append(track)
        else:
            self.tracks.insert(index, track)

    def create_audio_track(self, index):
        track = FakeTrack(name="Audio Track", has_midi_input=False)
        if index == -1:
            self.tracks.append(track)
        else:
            self.tracks.insert(index, track)

    def create_return_track(self):
        # Real Live's Song.create_return_track() takes no arguments; new
        # return tracks are always appended at the end.
        self.return_tracks.append(FakeTrack(name="Return Track", num_clip_slots=0))

    def delete_return_track(self, index):
        del self.return_tracks[index]

    def delete_track(self, index):
        del self.tracks[index]

    def duplicate_track(self, index):
        original = self.tracks[index]
        copy = FakeTrack(name=original.name + " Copy")
        self.tracks.insert(index + 1, copy)

    def create_scene(self, index):
        scene = FakeScene(name="Scene")
        if index == -1:
            self.scenes.append(scene)
        else:
            self.scenes.insert(index, scene)

    def delete_scene(self, index):
        del self.scenes[index]

    def duplicate_scene(self, index):
        original = self.scenes[index]
        copy = FakeScene(name=original.name + " Copy")
        self.scenes.insert(index + 1, copy)

    def stop_all_clips(self):
        pass

    def start_playing(self):
        self.is_playing = True

    def stop_playing(self):
        self.is_playing = False

    def continue_playing(self):
        self.is_playing = True

    def undo(self):
        self._undo_called = True

    def redo(self):
        self._redo_called = True

    def set_or_delete_cue(self):
        self.cue_points.append(FakeCuePoint("Cue", self.current_song_time))


class FakeBrowserItem:
    def __init__(self, name, uri=None, is_device=False, is_loadable=False, children=None):
        self.name = name
        self.uri = uri or "query:Fake#{0}".format(name)
        self.is_device = is_device
        self.is_loadable = is_loadable
        self.children = children or []


class FakeBrowser:
    def __init__(self):
        self.instruments = FakeBrowserItem("Instruments", uri="root:instruments", children=[
            FakeBrowserItem("Bass", is_loadable=True, is_device=True),
        ])
        self.sounds = FakeBrowserItem("Sounds", uri="root:sounds")
        self.drums = FakeBrowserItem("Drums", uri="root:drums", children=[
            FakeBrowserItem("Drum Rack", is_loadable=True, is_device=True, uri="Drums/Drum Rack"),
        ])
        self.audio_effects = FakeBrowserItem("Audio Effects", uri="root:audio_effects")
        self.midi_effects = FakeBrowserItem("MIDI Effects", uri="root:midi_effects")

        self.loaded_items = []
        self.previewed_items = []
        self.preview_stopped = False

    def load_item(self, item):
        self.loaded_items.append(item)

    def preview_item(self, item):
        self.previewed_items.append(item)

    def stop_preview(self):
        self.preview_stopped = True


class FakeApplication:
    def __init__(self):
        self.browser = FakeBrowser()

    def get_major_version(self):
        return 12

    def get_minor_version(self):
        return 0

    def get_bugfix_version(self):
        return 5


def make_context(song=None, application=None, logger=None):
    """Build a dispatcher.LiveContext wired to fakes."""
    from AbletonMCP_Remote_Script.dispatcher import LiveContext

    song = song or FakeSong()
    application = application or FakeApplication()
    return LiveContext(song=song, application_getter=lambda: application, logger=logger)
