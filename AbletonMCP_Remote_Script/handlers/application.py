# AbletonMCP/handlers/application.py
from __future__ import absolute_import, print_function, unicode_literals

from ..dispatcher import command


@command("get_application_info")
def get_application_info(ctx):
    app = ctx.application()
    return {
        "major_version": app.get_major_version(),
        "minor_version": app.get_minor_version(),
        "bugfix_version": app.get_bugfix_version(),
    }
