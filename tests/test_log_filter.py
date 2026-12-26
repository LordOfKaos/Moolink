"""The library's 'Unknown tire PressureUnit 3' warning is demoted to debug."""

from __future__ import annotations

import inspect
import logging

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from hyundai_kia_connect_api import GspaApiEU

from custom_components.moolink.const import DOMAIN
from custom_components.moolink.log_filter import (
    LIBRARY_LOGGER,
    TyrePressureUnitFilter,
    install_tyre_pressure_filter,
)

# The library's own call, as GspaApiEU makes it.
MESSAGE = "%s - Unknown tire PressureUnit %r; tire pressure values ignored"


@pytest.fixture
def library_logger():
    logger = logging.getLogger(LIBRARY_LOGGER)
    install_tyre_pressure_filter()
    yield logger
    for f in [f for f in logger.filters if isinstance(f, TyrePressureUnitFilter)]:
        logger.removeFilter(f)


def test_library_still_logs_the_message() -> None:
    source = inspect.getsource(GspaApiEU)
    assert MESSAGE in source
    assert GspaApiEU.__name__ == LIBRARY_LOGGER


def test_unit_3_is_hidden(library_logger, caplog: pytest.LogCaptureFixture) -> None:
    library_logger.setLevel(logging.INFO)
    with caplog.at_level(logging.INFO, logger=LIBRARY_LOGGER):
        library_logger.warning(MESSAGE, "hyundai_kia_connect_api", 3)
    assert "PressureUnit" not in caplog.text


def test_unit_3_shows_as_debug_with_debug_logging(
    library_logger, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.DEBUG, logger=LIBRARY_LOGGER):
        library_logger.warning(MESSAGE, "hyundai_kia_connect_api", 3)
    [record] = [r for r in caplog.records if "PressureUnit" in r.getMessage()]
    assert record.levelno == logging.DEBUG
    assert record.levelname == "DEBUG"


def test_other_units_still_warn(
    library_logger, caplog: pytest.LogCaptureFixture
) -> None:
    library_logger.setLevel(logging.INFO)
    with caplog.at_level(logging.INFO, logger=LIBRARY_LOGGER):
        library_logger.warning(MESSAGE, "hyundai_kia_connect_api", 7)
        library_logger.warning("something else went wrong")
    assert [r.levelno for r in caplog.records] == [logging.WARNING] * 2


def test_installed_once(library_logger) -> None:
    install_tyre_pressure_filter()
    install_tyre_pressure_filter()
    filters = [
        f for f in library_logger.filters if isinstance(f, TyrePressureUnitFilter)
    ]
    assert len(filters) == 1


async def test_setup_installs_filter(hass: HomeAssistant, library_logger) -> None:
    for f in list(library_logger.filters):
        library_logger.removeFilter(f)
    assert await async_setup_component(hass, DOMAIN, {})
    assert any(isinstance(f, TyrePressureUnitFilter) for f in library_logger.filters)
