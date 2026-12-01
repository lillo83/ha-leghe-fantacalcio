from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.helpers.device_registry import DeviceInfo


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([FantaSensor(entry, key, name) for key, name in (
        ("matchday", "Giornata Serie A"), ("competition_matchday", "Giornata competizione"))])


class FantaSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True
    _attr_icon = "mdi:soccer"

    def __init__(self, entry, key, name):
        super().__init__(entry.runtime_data)
        self.key = key
        self._attr_name = name
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={("leghe_fantacalcio", entry.entry_id)},
            name=entry.data["team_name"], manufacturer="Leghe Fantacalcio")

    @property
    def native_value(self):
        return self.coordinator.data.get(self.key)
