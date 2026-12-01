from datetime import timedelta
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
import logging
from .api import Api, ApiError, AuthError

DOMAIN = "leghe_fantacalcio"


async def async_setup_entry(hass, entry):
    api = Api(async_get_clientsession(hass), entry.data)

    async def update():
        try:
            return await api.fetch()
        except AuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except ApiError as err:
            raise UpdateFailed(str(err)) from err

    coordinator = DataUpdateCoordinator(hass, logging.getLogger(__name__),
        name=DOMAIN, update_method=update, update_interval=timedelta(minutes=15))
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, ["sensor"])
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, ["sensor"])
