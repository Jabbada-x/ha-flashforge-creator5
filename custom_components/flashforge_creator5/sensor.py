"""Read-only printer sensors."""

from dataclasses import dataclass
from math import isfinite
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfLength, UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import PrinterCoordinator
from .const import CONF_MODEL, DOMAIN


@dataclass(frozen=True, kw_only=True)
class PrinterSensorDescription(SensorEntityDescription):
    """Map an entity to a field in the printer's status response."""

    field: str
    index: int | None = None


SENSORS = (
    PrinterSensorDescription(key="status", translation_key="status", field="status"),
    PrinterSensorDescription(key="file", translation_key="file", field="printFileName"),
    PrinterSensorDescription(
        key="progress", translation_key="progress", field="printProgress",
        native_unit_of_measurement=PERCENTAGE,
    ),
    PrinterSensorDescription(
        key="remaining", translation_key="remaining", field="estimatedTime",
        device_class=SensorDeviceClass.DURATION, native_unit_of_measurement=UnitOfTime.SECONDS,
    ),
    PrinterSensorDescription(
        key="bed", translation_key="bed", field="platTemp",
        device_class=SensorDeviceClass.TEMPERATURE, native_unit_of_measurement=UnitOfTemperature.CELSIUS,
    ),
    *(
        PrinterSensorDescription(
            key=f"tool_{index + 1}", translation_key="tool", field="nozzleTemps", index=index,
            device_class=SensorDeviceClass.TEMPERATURE,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        )
        for index in range(4)
    ),
    PrinterSensorDescription(
        key="bed_target", translation_key="bed_target", field="platTargetTemp",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
    ),
    *(
        PrinterSensorDescription(
            key=f"tool_{index + 1}_target", translation_key="tool_target",
            field="nozzleTargetTemps", index=index,
            device_class=SensorDeviceClass.TEMPERATURE,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        )
        for index in range(4)
    ),
    PrinterSensorDescription(
        key="total_print_time",
        translation_key="total_print_time",
        field="cumulativePrintTime",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        state_class=SensorStateClass.TOTAL_INCREASING,
    ),
    PrinterSensorDescription(
        key="total_filament",
        translation_key="total_filament",
        field="cumulativeFilament",
        device_class=SensorDeviceClass.DISTANCE,
        native_unit_of_measurement=UnitOfLength.METERS,
        state_class=SensorStateClass.TOTAL_INCREASING,
    ),
    PrinterSensorDescription(
        key="elapsed_print_time",
        translation_key="elapsed_print_time",
        field="printDuration",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
    ),
)

CHAMBER = PrinterSensorDescription(
    key="chamber", translation_key="chamber", field="chamberTemp",
    device_class=SensorDeviceClass.TEMPERATURE, native_unit_of_measurement=UnitOfTemperature.CELSIUS,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry[PrinterCoordinator],
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Register status and temperature sensors."""
    descriptions = (*SENSORS, CHAMBER) if entry.data[CONF_MODEL] == "Creator 5 Pro" else SENSORS
    async_add_entities(PrinterSensor(entry, description) for description in descriptions)


class PrinterSensor(CoordinatorEntity[PrinterCoordinator], SensorEntity):
    """Expose one value from the shared status response."""

    _attr_has_entity_name = True
    entity_description: PrinterSensorDescription

    def __init__(
        self, entry: ConfigEntry[PrinterCoordinator], description: PrinterSensorDescription
    ) -> None:
        super().__init__(entry.runtime_data)
        self.entity_description = description
        self._attr_unique_id = f"{entry.unique_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id)},
            manufacturer="FlashForge",
            model=entry.data[CONF_MODEL],
            name=entry.title,
        )
        if description.index is not None:
            self._attr_translation_placeholders = {"number": str(description.index + 1)}

    @property
    def native_value(self) -> str | float | None:
        """Return the current reading, treating missing fields as unknown."""
        return read_value(self.coordinator.data, self.entity_description)


def read_value(data: dict[str, Any], description: PrinterSensorDescription) -> str | float | None:
    """Normalize a single status field for Home Assistant."""
    value = data.get(description.field)
    if description.index is not None:
        if not isinstance(value, list) or len(value) <= description.index:
            return None
        value = value[description.index]

    if description.native_unit_of_measurement is None:
        return value.strip() or None if isinstance(value, str) else None

    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
        return None
    if description.key == "progress":
        return round(value * 100, 1) if 0 <= value <= 1 else None
    if description.device_class == SensorDeviceClass.TEMPERATURE:
        return value if value > -50 else None
    return value if value >= 0 else None
