"""Config flow for the AppieLink integration."""

from __future__ import annotations

import typing
from dataclasses import dataclass, fields
from typing import TYPE_CHECKING, Any

from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntry, ConfigEntryBaseFlow, ConfigFlowResult, ConfigSubentryFlow
from homeassistant.core import HomeAssistant, callback

from .const import (
    DOMAIN,
)

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator, Callable
    from types import MappingProxyType


@dataclass
class AppieDeviceSettings:
    """Holds all parameters to create a AppieDevice."""

    entry_id: str = ""

    async def create(self, hass: HomeAssistant) -> typing.Self:
        """Create the client asynchronously through the hass executor."""
        raise NotImplementedError

    def serialize(self) -> dict[str, str]:
        """Prepare settings for disk storage."""
        cloned = {}
        for f in fields(self):
            if f.metadata.get("serialize", True):
                cloned[f.name] = getattr(self, f.name)
        return cloned

    @staticmethod
    def unserialize(obj: MappingProxyType[str, Any], entry_id: str) -> AppieDeviceSettings:
        """Read settings from disk storage."""
        obj2 = dict(obj)
        zelf = AppieDeviceSettings(**obj2)
        zelf.entry_id = entry_id
        return zelf

    @staticmethod
    def default() -> AppieDeviceSettings:
        """Create sane default settings."""
        return AppieDeviceSettings()

    async def generate_ui(
        self, form: ConfigEntryBaseFlow, input_getter: Callable[[Any], Any | None]
    ) -> AsyncGenerator[ConfigFlowResult | bool, Any]:
        """Generate the user interface used in setup as generator."""
        yield False
        raise NotImplementedError


class AuthenticationFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handles the user input for setting up a AppieDevice."""

    VERSION = 2

    def __init__(self) -> None:
        """Create the flow object."""
        self.settings = AppieDeviceSettings.default()
        self.state = self.settings.generate_ui(self, lambda x: self.user_input.get(x))
        self.user_input: dict[str, Any] = {}

    @classmethod
    @callback
    def async_get_supported_subentry_types(cls, _config_entry: ConfigEntry) -> dict[str, type[ConfigSubentryFlow]]:
        """Return subentries supported by this integration."""
        return {}

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> AppieOptionsFlow:
        """Create the options flow object."""
        return AppieOptionsFlow(config_entry)

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Handle the initial step."""
        self.user_input = user_input or {}
        result = await anext(self.state)
        if result is True:
            return self.async_create_entry(
                title="AppieLink",
                data={},
                options=self.settings.serialize(),
                subentries=[],
            )
        if result is False:
            return self.async_abort(reason=f"The data you entered yielded no usable configuration: {self.user_input}")
        return result


class AppieOptionsFlow(config_entries.OptionsFlowWithReload):
    """The UI configuration flow as a generator."""

    def __init__(self, config_entry: ConfigEntry) -> None:
        """Create the generator for later use."""
        self.user_input: dict[str, Any] = {}
        self.settings = AppieDeviceSettings.unserialize(config_entry.options, config_entry.entry_id)
        self.state = self.settings.generate_ui(self, lambda x: self.user_input.get(x))

    async def async_step_init(self, user_input: dict[str, Any] | None) -> ConfigFlowResult:
        """Step through the generator to show the next form or action."""
        self.user_input = user_input or {}
        result = await anext(self.state)
        if result is True:
            return self.async_create_entry(title=self.config_entry.title, data=self.settings.serialize())
        if result is False:
            return self.async_abort(reason=f"The data you entered yielded no usable configuration: {self.user_input}")
        return result
