"""Experimental, manually operated T1 nozzle temperature controls."""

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
from .const import CONF_MODEL, DOMAIN

T1_PREHEAT_CELSIUS = 200
PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry[PrinterCoordinator],
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Expose the manual T1 controls on the existing printer device."""
    lock = Lock()
    async_add_entities(
        [
            T1Button(entry, lock, "preheat_t1", T1_PREHEAT_CELSIUS),
            T1Button(entry, lock, "turn_off_t1", 0),
        ]
    )


class T1Button(CoordinatorEntity[PrinterCoordinator], ButtonEntity):
    """Send and verify a single T1 target change."""

    _attr_has_entity_name = True

    def __init__(
        self,
        entry: ConfigEntry[PrinterCoordinator],
        lock: Lock,
        key: str,
        target: int,
    ) -> None:
        super().__init__(entry.runtime_data)
        self._lock = lock
        self._target = target
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.unique_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id)},
            manufacturer="FlashForge",
            model=entry.data[CONF_MODEL],
            name=entry.title,
        )

    async def async_press(self) -> None:
        """Apply the target after a fresh check that the printer is idle."""
        async with self._lock:
            try:
                await self.coordinator.client.set_t1_target(self._target)
            except PrinterError as err:
                raise HomeAssistantError(
                    f"{err}. Check T1 at the printer panel and turn it off there if needed."
                ) from err
            await self.coordinator.async_request_refresh()
