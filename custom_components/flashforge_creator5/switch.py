"""Expose the printer's chamber light as a switch."""

from asyncio import Lock
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import PrinterCoordinator
from .api import PrinterError
from .const import CONF_MODEL, DOMAIN

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry[PrinterCoordinator],
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add the chamber light switch."""
    async_add_entities([ChamberLight(entry)])


class ChamberLight(CoordinatorEntity[PrinterCoordinator], SwitchEntity):
    """Read and change the printer's chamber LED."""

    _attr_has_entity_name = True
    _attr_translation_key = "chamber_light"

    def __init__(self, entry: ConfigEntry[PrinterCoordinator]) -> None:
        super().__init__(entry.runtime_data)
        self._lock = Lock()
        self._attr_unique_id = f"{entry.unique_id}_chamber_light"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id)},
            manufacturer="FlashForge",
            model=entry.data[CONF_MODEL],
            name=entry.title,
        )

    @property
    def is_on(self) -> bool | None:
        """Reflect reported status, including external changes."""
        return {"open": True, "close": False}.get(
            self.coordinator.data.get("lightStatus")
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on the light."""
        await self._set_light(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off the light."""
        await self._set_light(False)

    async def _set_light(self, enabled: bool) -> None:
        async with self._lock:
            try:
                await self.coordinator.client.set_light(enabled)
            except PrinterError as err:
                raise HomeAssistantError(f"Unable to change the printer light: {err}") from err
            await self.coordinator.async_refresh()
