# MCP_Server/tools/devices.py
from __future__ import annotations

import json
import logging
from typing import Union

from mcp.server.fastmcp import Context

from ..connection import get_ableton_connection
from ..mcp_instance import mcp

logger = logging.getLogger("AbletonMCPServer")


@mcp.tool()
def list_devices(ctx: Context, track_index: int) -> str:
    """List the devices on a track."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("list_devices", {"track_index": track_index})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error listing devices: {str(e)}")
        return f"Error listing devices: {str(e)}"


@mcp.tool()
def get_device_info(ctx: Context, track_index: int, device_index: int) -> str:
    """Get detailed information about a device on a track."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command(
            "get_device_info", {"track_index": track_index, "device_index": device_index})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting device info: {str(e)}")
        return f"Error getting device info: {str(e)}"


@mcp.tool()
def load_instrument_or_effect(ctx: Context, track_index: int, uri: str) -> str:
    """
    Load an instrument or effect onto a track using its browser URI.

    Parameters:
    - track_index: The index of the track to load the instrument on
    - uri: The URI of the instrument or effect to load (e.g., 'query:Synths#Instrument%20Rack:Bass:FileId_5116')
    """
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command(
            "load_browser_item", {"track_index": track_index, "item_uri": uri})
        if result.get("loaded", False):
            return f"Loaded '{result.get('item_name')}' on track {track_index}"
        return f"Failed to load instrument with URI '{uri}'"
    except Exception as e:
        logger.error(f"Error loading instrument by URI: {str(e)}")
        return f"Error loading instrument by URI: {str(e)}"


@mcp.tool()
def load_browser_item(ctx: Context, track_index: int, item_uri: str) -> str:
    """
    Load any browser item (instrument, effect, sample, or preset) onto a track by URI.

    This is the generic form of load_instrument_or_effect -- use it for browser
    items that aren't instruments or effects (e.g. audio samples).
    """
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command(
            "load_browser_item", {"track_index": track_index, "item_uri": item_uri})
        if result.get("loaded", False):
            return f"Loaded '{result.get('item_name')}' on track {track_index}"
        return f"Failed to load browser item with URI '{item_uri}'"
    except Exception as e:
        logger.error(f"Error loading browser item: {str(e)}")
        return f"Error loading browser item: {str(e)}"


@mcp.tool()
def delete_device(ctx: Context, track_index: int, device_index: int) -> str:
    """Remove a device from a track."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command(
            "delete_device", {"track_index": track_index, "device_index": device_index})
        return f"Deleted device {device_index} on track {track_index}"
    except Exception as e:
        logger.error(f"Error deleting device: {str(e)}")
        return f"Error deleting device: {str(e)}"


@mcp.tool()
def set_device_active(ctx: Context, track_index: int, device_index: int, active: bool) -> str:
    """Turn a device on or off."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_device_active", {
            "track_index": track_index, "device_index": device_index, "active": active})
        return f"Device {device_index} on track {track_index} active={result.get('is_active')}"
    except Exception as e:
        logger.error(f"Error setting device active state: {str(e)}")
        return f"Error setting device active state: {str(e)}"


@mcp.tool()
def list_device_parameters(ctx: Context, track_index: int, device_index: int) -> str:
    """List all parameters exposed by a device."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("list_device_parameters", {
            "track_index": track_index, "device_index": device_index})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error listing device parameters: {str(e)}")
        return f"Error listing device parameters: {str(e)}"


@mcp.tool()
def get_device_parameter(
    ctx: Context, track_index: int, device_index: int, parameter: Union[str, int]
) -> str:
    """Get a device parameter's current value, range, and quantized states."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_device_parameter", {
            "track_index": track_index, "device_index": device_index, "parameter": parameter})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting device parameter: {str(e)}")
        return f"Error getting device parameter: {str(e)}"


@mcp.tool()
def set_device_parameter(
    ctx: Context, track_index: int, device_index: int, parameter: Union[str, int], value: float
) -> str:
    """
    Set a device parameter's value.

    Parameters:
    - parameter: Parameter name or index (see list_device_parameters)
    - value: New value, clamped to the parameter's [min, max] range
    """
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_device_parameter", {
            "track_index": track_index, "device_index": device_index,
            "parameter": parameter, "value": value})
        return f"Set '{result.get('name')}' to {result.get('value')}"
    except Exception as e:
        logger.error(f"Error setting device parameter: {str(e)}")
        return f"Error setting device parameter: {str(e)}"


@mcp.tool()
def list_rack_chains(ctx: Context, track_index: int, device_index: int) -> str:
    """List the chains inside a rack device (Instrument/Drum/Audio/MIDI Rack)."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command(
            "list_rack_chains", {"track_index": track_index, "device_index": device_index})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error listing rack chains: {str(e)}")
        return f"Error listing rack chains: {str(e)}"


@mcp.tool()
def get_chain_info(ctx: Context, track_index: int, device_index: int, chain_index: int) -> str:
    """Get detailed information about a chain inside a rack device."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_chain_info", {
            "track_index": track_index, "device_index": device_index, "chain_index": chain_index})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting chain info: {str(e)}")
        return f"Error getting chain info: {str(e)}"


@mcp.tool()
def list_drum_pads(ctx: Context, track_index: int, device_index: int) -> str:
    """List the populated drum pads of a Drum Rack device."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command(
            "list_drum_pads", {"track_index": track_index, "device_index": device_index})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error listing drum pads: {str(e)}")
        return f"Error listing drum pads: {str(e)}"


@mcp.tool()
def load_drum_kit(ctx: Context, track_index: int, rack_uri: str, kit_path: str) -> str:
    """
    Load a drum rack and then load a specific drum kit into it.

    Parameters:
    - track_index: The index of the track to load on
    - rack_uri: The URI of the drum rack to load (e.g., 'Drums/Drum Rack')
    - kit_path: Path to the drum kit inside the browser (e.g., 'drums/acoustic/kit1')
    """
    try:
        ableton = get_ableton_connection()

        result = ableton.send_command(
            "load_browser_item", {"track_index": track_index, "item_uri": rack_uri})
        if not result.get("loaded", False):
            return f"Failed to load drum rack with URI '{rack_uri}'"

        kit_result = ableton.send_command("get_browser_items_at_path", {"path": kit_path})
        if "error" in kit_result:
            return f"Loaded drum rack but failed to find drum kit: {kit_result.get('error')}"

        kit_items = kit_result.get("items", [])
        loadable_kits = [item for item in kit_items if item.get("is_loadable", False)]
        if not loadable_kits:
            return f"Loaded drum rack but no loadable drum kits found at '{kit_path}'"

        kit_uri = loadable_kits[0].get("uri")
        ableton.send_command(
            "load_browser_item", {"track_index": track_index, "item_uri": kit_uri})

        return f"Loaded drum rack and kit '{loadable_kits[0].get('name')}' on track {track_index}"
    except Exception as e:
        logger.error(f"Error loading drum kit: {str(e)}")
        return f"Error loading drum kit: {str(e)}"
