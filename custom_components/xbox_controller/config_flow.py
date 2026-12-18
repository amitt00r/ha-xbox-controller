"""Config flow: from Bluetooth discovery, or pick/enter an address."""

from __future__ import annotations

import re
from typing import Any

import voluptuous as vol

from homeassistant.components.bluetooth import (
    BluetoothServiceInfoBleak,
    async_discovered_service_info,
)
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_ADDRESS

from .const import DOMAIN, NAME

MAC = re.compile(r"^([0-9A-F]{2}:){5}[0-9A-F]{2}$")


class XboxControllerConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._address: str | None = None

    async def async_step_bluetooth(
        self, discovery_info: BluetoothServiceInfoBleak
    ) -> ConfigFlowResult:
        await self.async_set_unique_id(discovery_info.address.upper())
        self._abort_if_unique_id_configured()
        self._address = discovery_info.address.upper()
        self.context["title_placeholders"] = {"address": self._address}
        return await self.async_step_confirm()

    async def async_step_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self._create(self._address)
        self._set_confirm_only()
        return self.async_show_form(
            step_id="confirm", description_placeholders={"address": self._address}
        )

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            address = user_input[CONF_ADDRESS].strip().upper()
            if not MAC.match(address):
                errors[CONF_ADDRESS] = "invalid_address"
            else:
                await self.async_set_unique_id(address)
                self._abort_if_unique_id_configured()
                return self._create(address)
        seen = sorted(
            {
                i.address.upper()
                for i in async_discovered_service_info(self.hass, connectable=False)
                if i.name == NAME
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {vol.Required(CONF_ADDRESS, default=seen[0] if seen else ""): str}
            ),
            errors=errors,
        )

    def _create(self, address: str) -> ConfigFlowResult:
        return self.async_create_entry(
            title=f"{NAME} {address[-5:]}", data={CONF_ADDRESS: address}
        )
