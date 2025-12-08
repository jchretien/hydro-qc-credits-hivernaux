"""Sensor platform for Hydro-Québec Peak Events."""
from __future__ import annotations

import asyncio
import logging
from datetime import timedelta

import aiohttp
from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import ConfigType, DiscoveryInfoType

from .api import HydroQCApiClient

_LOGGER = logging.getLogger(__name__)

SCAN_INTERVAL = timedelta(minutes=5)
DEFAULT_NAME = "Hydro-Québec Peak Events"


async def async_setup_platform(
    hass: HomeAssistant,
    config: ConfigType,
    async_add_entities: AddEntitiesCallback,
    discovery_info: DiscoveryInfoType | None = None,
) -> None:
    """Set up the Hydro-Québec Peak Events sensor platform."""
    name = config.get(CONF_NAME, DEFAULT_NAME)
    session = async_get_clientsession(hass)
    api_client = HydroQCApiClient(session)

    async_add_entities([HydroQCPeakEventsSensor(api_client, name)], True)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Hydro-Québec Peak Events sensor from a config entry."""
    name = entry.data.get(CONF_NAME, DEFAULT_NAME)
    session = async_get_clientsession(hass)
    api_client = HydroQCApiClient(session)

    async_add_entities([HydroQCPeakEventsSensor(api_client, name)], True)


class HydroQCPeakEventsSensor(SensorEntity):
    """Representation of a Hydro-Québec Peak Events sensor."""

    _attr_icon = "mdi:flash"

    def __init__(self, api_client: HydroQCApiClient, name: str) -> None:
        """Initialize the sensor."""
        self._api_client = api_client
        self._attr_name = name
        # Use a fixed unique_id to ensure consistency
        import re
        sanitized_name = re.sub(r'[^a-z0-9_]', '_', name.lower())
        self._attr_unique_id = f"hydro_qc_peak_events_{sanitized_name}"
        self._state = "Normal"
        self._events = []
        self._attr_extra_state_attributes = {}

    @property
    def state(self) -> str:
        """Return the state of the sensor."""
        return self._state

    @property
    def available(self) -> bool:
        """Return if the sensor is available."""
        return self._state is not None

    async def async_update(self) -> None:
        """Fetch new state data for the sensor."""
        try:
            self._events = await self._api_client.get_peak_events()
            self._state = self._api_client.get_current_state(self._events)

            # Add event details to attributes
            if self._events:
                self._attr_extra_state_attributes = {
                    "total_events": len(self._events),
                    "events": [
                        {
                            "type": event.get("fields", {}).get("type_evenement", "Unknown"),
                            "start": event.get("fields", {}).get("datedebut"),
                            "end": event.get("fields", {}).get("datefin"),
                        }
                        for event in self._events[:5]  # Limit to 5 events in attributes
                    ],
                }
            else:
                self._attr_extra_state_attributes = {"total_events": 0, "events": []}

            _LOGGER.debug(
                "Updated Hydro-Québec Peak Events sensor. State: %s, Events: %d",
                self._state,
                len(self._events),
            )

        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            _LOGGER.error("Error updating Hydro-Québec Peak Events sensor: %s", err)
            self._state = None
