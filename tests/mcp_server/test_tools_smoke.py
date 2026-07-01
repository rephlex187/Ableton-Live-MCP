"""Cross-cutting regression test: every registered @mcp.tool must

1. Send only command types that the Remote Script dispatcher actually knows
   about (catches typos/drift between MCP_Server/tools/* and
   AbletonMCP_Remote_Script/handlers/*), and
2. Return a string without raising, even when the (fake) Remote Script
   replies with an empty/minimal result.

Per-domain test files cover exact command names, params, and formatting for
the interesting/representative cases; this test provides blanket coverage
across the full tool surface.
"""
from __future__ import annotations

import inspect
import typing

from MCP_Server.mcp_instance import mcp
from AbletonMCP_Remote_Script.dispatcher import known_commands

# Tools that compose multiple Remote Script commands themselves and so are
# expected *not* to appear as a command name in the dispatcher registry.
COMPOSED_TOOLS = {"load_drum_kit", "load_instrument_or_effect"}


def _synthesize_value(annotation):
    origin = typing.get_origin(annotation)
    if origin is typing.Union:
        args = [a for a in typing.get_args(annotation) if a is not type(None)]
        return _synthesize_value(args[0]) if args else "test"
    if origin in (list, List := getattr(typing, "List", list)):
        return []
    if origin is dict:
        return {}
    if annotation is bool:
        return True
    if annotation is int:
        return 0
    if annotation is float:
        return 1.0
    if annotation is str:
        return "test"
    return "test"


def _synthesize_kwargs(func):
    sig = inspect.signature(func, eval_str=True)
    kwargs = {}
    for name, param in sig.parameters.items():
        if name == "ctx":
            continue
        if param.default is not inspect._empty:
            continue  # exercise the tool's own default
        kwargs[name] = _synthesize_value(param.annotation)
    return kwargs


def _all_tools():
    return sorted(mcp._tool_manager._tools.items())


def test_every_tool_is_registered_and_documented():
    tools = _all_tools()
    assert len(tools) > 100
    for name, tool in tools:
        assert tool.fn.__doc__, f"Tool '{name}' is missing a docstring"


def test_every_tool_calls_a_known_remote_script_command(fake_connection, ctx):
    known = set(known_commands())
    failures = []

    for name, tool in _all_tools():
        fake_connection.calls.clear()
        kwargs = _synthesize_kwargs(tool.fn)
        try:
            result = tool.fn(ctx, **kwargs)
        except Exception as e:  # pragma: no cover - failure path reported below
            failures.append(f"{name} raised {e!r}")
            continue

        if not isinstance(result, str):
            failures.append(f"{name} did not return a str (got {type(result)!r})")

        for command_type, _params in fake_connection.calls:
            if name not in COMPOSED_TOOLS and command_type not in known:
                failures.append(
                    f"{name} sent unknown command '{command_type}'")

    assert not failures, "\n".join(failures)


def test_every_tool_surfaces_connection_errors_gracefully(ctx, monkeypatch):
    """If Ableton is unreachable, tools should return a message, not raise."""

    def boom():
        raise Exception("Could not connect to Ableton. Make sure the Remote Script is running.")

    from MCP_Server.tools import (
        application, automation, browser, clips, devices, mixer, scenes,
        session, tracks, transport,
    )

    modules = [
        application, session, transport, tracks, mixer, clips, scenes,
        devices, automation, browser,
    ]
    for module in modules:
        monkeypatch.setattr(module, "get_ableton_connection", boom)

    for name, tool in _all_tools():
        kwargs = _synthesize_kwargs(tool.fn)
        result = tool.fn(ctx, **kwargs)
        assert isinstance(result, str)
        assert "error" in result.lower(), f"{name} did not report the connection error"
