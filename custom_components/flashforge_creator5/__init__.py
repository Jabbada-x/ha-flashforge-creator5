"""Home Assistant integration for FlashForge Creator 5 printers."""

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import PrinterClient, PrinterError
from .const import CONF_CHECK_CODE, CONF_SERIAL_NUMBER, DOMAIN, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.SENSOR, Platform.BUTTON, Platform.NUMBER, Platform.CAMERA, Platform.SWITCH]


class PrinterCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Share one status request across all printer entities."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            config_entry=entry,
            update_interval=timedelta(seconds=SCAN_INTERVAL),
            always_update=False,
        )
        self.client = PrinterClient(
            async_get_clientsession(hass),
            entry.data[CONF_HOST],
            entry.data[CONF_SERIAL_NUMBER],
            entry.data[CONF_CHECK_CODE],
        )

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            return await self.client.get_detail()
        except PrinterError as err:
            raise UpdateFailed("Printer status unavailable. Check LAN mode and credentials.") from err


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry[PrinterCoordinator]
) -> bool:
    """Set up a printer after its first successful status request."""
    coordinator = PrinterCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: ConfigEntry[PrinterCoordinator]
) -> bool:
    """Unload the printer's entities."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
