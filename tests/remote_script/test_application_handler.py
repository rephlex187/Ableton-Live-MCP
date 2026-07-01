from AbletonMCP_Remote_Script.dispatcher import dispatch
from tests.fakes.live_objects import make_context


def test_get_application_info():
    ctx = make_context()
    r = dispatch(ctx, "get_application_info", {})
    assert r["status"] == "success"
    assert r["result"] == {"major_version": 12, "minor_version": 0, "bugfix_version": 5}
