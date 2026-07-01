# AbletonMCP/handlers/__init__.py
"""Importing this package registers every command handler with the dispatcher."""
from __future__ import absolute_import, print_function, unicode_literals

from . import application  # noqa: F401
from . import session  # noqa: F401
from . import transport  # noqa: F401
from . import tracks  # noqa: F401
from . import mixer  # noqa: F401
from . import clips  # noqa: F401
from . import scenes  # noqa: F401
from . import devices  # noqa: F401
from . import automation  # noqa: F401
from . import browser  # noqa: F401
