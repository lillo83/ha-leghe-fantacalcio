import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from .api import Api, ApiError, AuthError

DOMAIN = "leghe_fantacalcio"


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            await self.async_set_unique_id(str(user_input["team_id"]) + "_" + str(user_input["competition_id"]))
            self._abort_if_unique_id_configured()
            try:
                await Api(async_get_clientsession(self.hass), user_input).fetch()
            except AuthError:
                errors["base"] = "invalid_auth"
            except ApiError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(title=user_input["team_name"], data=user_input)
        return self.async_show_form(step_id="user", errors=errors, data_schema=vol.Schema({
            vol.Required("username"): str,
            vol.Required("password"): str,
            vol.Required("team_name"): str,
            vol.Required("team_id"): vol.All(vol.Coerce(int), vol.Range(min=1)),
            vol.Required("competition_id"): vol.All(vol.Coerce(int), vol.Range(min=1)),
        }))
