"""Set up or reconfigure a printer from the Home Assistant UI."""

from ipaddress import ip_address

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from .api import InvalidAuth, LanModeDisabled, PrinterClient, PrinterError, UnsupportedModel, get_model
from .const import CONF_CHECK_CODE, CONF_MODEL, CONF_SERIAL_NUMBER, DOMAIN


class Creator5ConfigFlow(ConfigFlow, domain=DOMAIN):
    """Validate LAN credentials before saving a configuration entry."""

    VERSION = 1

    async def async_step_user(self, user_input: dict | None = None) -> ConfigFlowResult:
        """Add a printer."""
        return await self._async_printer_form("user", user_input)

    async def async_step_reconfigure(self, user_input: dict | None = None) -> ConfigFlowResult:
        """Update the IP address or check code of this printer."""
        return await self._async_printer_form("reconfigure", user_input)

    async def _async_printer_form(
        self, step: str, user_input: dict | None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry() if step == "reconfigure" else None
        errors = {}
        if user_input is not None:
            try:
                host = str(ip_address(user_input[CONF_HOST].strip()))
            except ValueError:
                errors[CONF_HOST] = "invalid_ip"
            else:
                serial = user_input[CONF_SERIAL_NUMBER].strip()
                if entry is not None and serial.casefold() != entry.unique_id:
                    return self.async_abort(reason="wrong_printer")
                code = user_input[CONF_CHECK_CODE].strip()
                client = PrinterClient(async_get_clientsession(self.hass), host, serial, code)
                try:
                    detail = await client.get_detail()
                    model = get_model(detail)
                except InvalidAuth:
                    errors["base"] = "invalid_auth"
                except LanModeDisabled:
                    errors["base"] = "lan_mode_disabled"
                except UnsupportedModel:
                    errors["base"] = "unsupported_model"
                except PrinterError:
                    errors["base"] = "cannot_connect"
                else:
                    data = {
                        CONF_HOST: host,
                        CONF_SERIAL_NUMBER: serial,
                        CONF_CHECK_CODE: code,
                        CONF_MODEL: model,
                    }
                    if entry is not None:
                        return self.async_update_reload_and_abort(entry, data_updates=data)

                    await self.async_set_unique_id(serial.casefold())
                    self._abort_if_unique_id_configured()
                    name = detail.get("name")
                    title = name.strip() if isinstance(name, str) and name.strip() else model
                    return self.async_create_entry(title=title, data=data)

        defaults = user_input or (entry.data if entry else {})
        schema = vol.Schema(
            {
                vol.Required(CONF_HOST, description={"suggested_value": defaults.get(CONF_HOST, "")}): str,
                vol.Required(
                    CONF_SERIAL_NUMBER,
                    description={"suggested_value": defaults.get(CONF_SERIAL_NUMBER, "")},
                ): str,
                vol.Required(CONF_CHECK_CODE): TextSelector(
                    TextSelectorConfig(type=TextSelectorType.PASSWORD)
                ),
            }
        )
        return self.async_show_form(step_id=step, data_schema=schema, errors=errors)
