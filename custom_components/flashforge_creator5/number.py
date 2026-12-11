"""Store the manual preheat temperature for the printer."""

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import PrinterCoordinator
from .const import (
    CONF_MODEL,
    CONF_PREHEAT_TEMPERATURE,
    DEFAULT_PREHEAT_CELSIUS,
    DOMAIN,
    MAX_PREHEAT_CELSIUS,
    MIN_PREHEAT_CELSIUS,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry[PrinterCoordinator],
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add the saved preheat temperature to the printer device."""
    async_add_entities([PreheatTemperature(entry)])


class PreheatTemperature(NumberEntity):
    """Edit the saved setpoint without sending any command to the printer."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_translation_key = "preheat_temperature"
    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_min_value = MIN_PREHEAT_CELSIUS
    _attr_native_max_value = MAX_PREHEAT_CELSIUS
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX

    def __init__(self, entry: ConfigEntry[PrinterCoordinator]) -> None:
        self._entry = entry
        self._attr_unique_id = f"{entry.unique_id}_preheat_temperature"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id)},
            manufacturer="FlashForge",
            model=entry.data[CONF_MODEL],
            name=entry.title,
        )

    @property
    def native_value(self) -> int:
        return self._entry.options.get(CONF_PREHEAT_TEMPERATURE, DEFAULT_PREHEAT_CELSIUS)

    async def async_set_native_value(self, value: float) -> None:
        if not MIN_PREHEAT_CELSIUS <= value <= MAX_PREHEAT_CELSIUS or value % 1:
            raise HomeAssistantError(
                f"Choose a whole number between {MIN_PREHEAT_CELSIUS} and "
                f"{MAX_PREHEAT_CELSIUS} °C."
            )
        self.hass.config_entries.async_update_entry(
            self._entry,
            options={**self._entry.options, CONF_PREHEAT_TEMPERATURE: int(value)},
        )
        self.async_write_ha_state()
