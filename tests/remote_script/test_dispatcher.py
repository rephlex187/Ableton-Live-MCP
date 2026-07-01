from AbletonMCP_Remote_Script.dispatcher import COMMANDS, LiveContext, command, dispatch, known_commands
from AbletonMCP_Remote_Script.live_api_utils import LiveApiError
from tests.fakes.live_objects import make_context


def test_known_commands_include_core_domains():
    names = known_commands()
    for expected in (
        "get_session_info", "create_midi_track", "set_track_volume",
        "create_clip", "fire_scene", "list_devices", "insert_envelope_point",
        "get_browser_tree",
    ):
        assert expected in names


def test_dispatch_unknown_command_returns_error():
    ctx = make_context()
    response = dispatch(ctx, "not_a_real_command", {})
    assert response["status"] == "error"
    assert "Unknown command" in response["message"]


def test_dispatch_success_wraps_result():
    ctx = make_context()
    response = dispatch(ctx, "get_tempo", {})
    assert response["status"] == "success"
    assert response["result"] == {"tempo": ctx.song.tempo}


def test_dispatch_live_api_error_is_reported_cleanly():
    ctx = make_context()
    response = dispatch(ctx, "get_track_info", {"track_index": 999})
    assert response["status"] == "error"
    assert "out of range" in response["message"]


def test_dispatch_bad_params_reported_as_error():
    ctx = make_context()
    response = dispatch(ctx, "set_tempo", {"not_a_param": 1})
    assert response["status"] == "error"
    assert "Invalid parameters" in response["message"]


def test_dispatch_unexpected_exception_is_caught():
    @command("__test_boom__")
    def boom(ctx):
        raise RuntimeError("kaboom")

    try:
        ctx = make_context()
        response = dispatch(ctx, "__test_boom__", {})
        assert response["status"] == "error"
        assert "kaboom" in response["message"]
    finally:
        del COMMANDS["__test_boom__"]


def test_registering_duplicate_command_name_raises():
    @command("__test_dup__")
    def first(ctx):
        return {}

    try:
        raised = False
        try:
            @command("__test_dup__")
            def second(ctx):
                return {}
        except ValueError:
            raised = True
        assert raised
    finally:
        del COMMANDS["__test_dup__"]


def test_live_context_log_is_optional():
    ctx = LiveContext(song=object(), application_getter=lambda: object(), logger=None)
    ctx.log("this should not raise")


def test_live_context_application_uses_getter():
    sentinel = object()
    ctx = LiveContext(song=object(), application_getter=lambda: sentinel, logger=None)
    assert ctx.application() is sentinel
