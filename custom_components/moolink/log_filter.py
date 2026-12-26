"""Quieten a known, harmless warning from the Bluelink library.

Newer European cars report tyre pressure unit 3 with every per-tyre reading
at 0: they share only the low-pressure warnings, which Moolink shows. The
library doesn't know unit 3 and logs a warning on every update. Moolink
demotes that one warning to debug, so it stays visible with debug logging.
Any other unknown unit still warns.
"""

from __future__ import annotations

import logging

LIBRARY_LOGGER = "hyundai_kia_connect_api.GspaApiEU"
UNKNOWN_UNIT_MESSAGE = "Unknown tire PressureUnit"
KNOWN_HARMLESS_UNIT = 3


class TyrePressureUnitFilter(logging.Filter):
    """Demote the library's 'Unknown tire PressureUnit 3' warning to debug."""

    def filter(self, record: logging.LogRecord) -> bool:
        """Return whether the record should still be logged."""
        if (
            record.levelno == logging.WARNING
            and UNKNOWN_UNIT_MESSAGE in str(record.msg)
            and isinstance(record.args, tuple)
            and record.args
            and record.args[-1] == KNOWN_HARMLESS_UNIT
        ):
            record.levelno = logging.DEBUG
            record.levelname = logging.getLevelName(logging.DEBUG)
            return logging.getLogger(record.name).isEnabledFor(logging.DEBUG)
        return True


def install_tyre_pressure_filter() -> None:
    """Add the filter to the library's logger, once."""
    logger = logging.getLogger(LIBRARY_LOGGER)
    if not any(isinstance(f, TyrePressureUnitFilter) for f in logger.filters):
        logger.addFilter(TyrePressureUnitFilter())
