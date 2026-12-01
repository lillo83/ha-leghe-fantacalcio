import logging
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from .api import Api, ApiError, AuthError, TeamError, TokenError, CompetitionError

DOMAIN = "leghe_fantacalcio"
_LOGGER = logging.getLogger(__name__)


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            await self.async_set_unique_id(str(user_input["team_id"]) + "_" + str(user_input["competition_id"]))
            self._abort_if_unique_id_configured()
            try:
                await Api(async_get_clientsession(self.hass), user_input).fetch()
            except TeamError:
                errors["base"] = "team_not_found"
            except TokenError:
                errors["base"] = "token_missing"
            except CompetitionError:
                errors["base"] = "competition_denied"
            except AuthError as err:
                _LOGGER.warning("Leghe FC authentication: %s", err)
                errors["base"] = "invalid_auth"
            except ApiError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(title=user_input["team_name"], data=user_input)
        return self.async_show_form(step_id="user", errors=errors, data_schema=vol.Schema({
            vol.Required("username", default=(user_input or {}).get("username", "")): str,
            vol.Required("password"): str,
            vol.Required("team_name", default=(user_input or {}).get("team_name", "")): str,
            vol.Required("team_id", default=(user_input or {}).get("team_id", 1)): vol.All(vol.Coerce(int), vol.Range(min=1)),
            vol.Required("competition_id", default=(user_input or {}).get("competition_id", 1)): vol.All(vol.Coerce(int), vol.Range(min=1)),
        }))
