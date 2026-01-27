"""The AppieLink integration."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo

from .config_flow import AppieDeviceSettings
from .const import (
    DOMAIN,
)

PLATFORMS = []


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry[AppieDevice]) -> bool:
    """Set up AppieLink from a config entry."""
    settings: AppieDeviceSettings = AppieDeviceSettings.unserialize(entry.options, entry.entry_id)
    device = AppieDevice(settings)
    await device.prepare(hass)
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = device
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok


@dataclass
class Entities:
    """The entities that the AppieDevice has references to."""


class AppieDevice:
    """Holds relevant data for multiple entities for the same model."""

    def __init__(self, settings: AppieDeviceSettings) -> None:
        """Create the home assistant device. Holds data stored in entries."""
        self.settings: AppieDeviceSettings = settings
        self.device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{self.settings.entry_id}")},
            entry_type=DeviceEntryType.SERVICE,
            name=f"{self.settings.entry_id}",
            manufacturer="AppieLink",
        )
        self.entities: Entities = Entities()

    async def prepare(self, hass: HomeAssistant) -> None:
        """Prepare."""

    def get_entities(self) -> Entities:
        """Add all relevant entities for this device."""
        return self.entities
