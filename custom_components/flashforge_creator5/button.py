"""Experimental, manually operated nozzle temperature controls."""

from asyncio import Lock

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import PrinterCoordinator
from .api import PrinterError
from .const import CONF_MODEL, CONF_PREHEAT_TEMPERATURE, DEFAULT_PREHEAT_CELSIUS, DOMAIN

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry[PrinterCoordinator],
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Expose the manual toolhead controls on the existing printer device."""
    lock = Lock()
    async_add_entities(
        NozzleButton(entry, lock, tool, action)
        for tool in range(1, 5)
        for action in ("preheat", "turn_off")
    )


class NozzleButton(CoordinatorEntity[PrinterCoordinator], ButtonEntity):
    """Send and verify a single toolhead target change."""

    _attr_has_entity_name = True

    def __init__(
        self,
        entry: ConfigEntry[PrinterCoordinator],
        lock: Lock,
        tool: int,
        action: str,
    ) -> None:
        super().__init__(entry.runtime_data)
        self._lock = lock
        self._tool = tool
        self._entry = entry
        self._preheat = action == "preheat"
        self._attr_translation_key = action
        self._attr_translation_placeholders = {"number": str(tool)}
        self._attr_unique_id = f"{entry.unique_id}_{action}_t{tool}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id)},
            manufacturer="FlashForge",
            model=entry.data[CONF_MODEL],
            name=entry.title,
        )

    async def async_press(self) -> None:
        """Apply the target after a fresh check that the printer is idle."""
        async with self._lock:
            target = 0
            if self._preheat:
                target = self._entry.options.get(
                    CONF_PREHEAT_TEMPERATURE, DEFAULT_PREHEAT_CELSIUS
                )
            try:
                await self.coordinator.client.set_nozzle_target(self._tool, target)
            except PrinterError as err:
                raise HomeAssistantError(
                    f"{err}. Check T{self._tool} at the printer panel and turn it off there if needed."
                ) from err
            await self.coordinator.async_request_refresh()
