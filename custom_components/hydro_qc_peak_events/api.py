"""API client for Hydro-Québec Peak Events."""
from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta, timezone
from typing import Any

import aiohttp

_LOGGER = logging.getLogger(__name__)

API_BASE_URL = "https://donnees.hydroquebec.com/api/explore/v2.1/catalog/datasets/evenements-pointe/records"
DEFAULT_TIMEOUT = 10


class HydroQCApiClient:
    """API client for Hydro-Québec peak events."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        """Initialize the API client."""
        self._session = session

    async def get_peak_events(self, date: datetime | None = None) -> list[dict[str, Any]]:
        """Fetch peak events from the API."""
        if date is None:
            date = datetime.now(timezone.utc)

        # Format dates for API query
        year = date.strftime("%Y")
        date_str = date.strftime("%Y/%m/%d")

        params = {
            "limit": 20,
            "refine": [
                f'datefin:"{year}"',
                f'datedebut:"{date_str}"',
                'offre:"CPC-D"'
            ]
        }

        try:
            async with asyncio.timeout(DEFAULT_TIMEOUT):
                async with self._session.get(API_BASE_URL, params=params) as response:
                    response.raise_for_status()
                    data = await response.json()
                    return data.get("results", [])
        except aiohttp.ClientError as err:
            _LOGGER.error("Error fetching data from Hydro-Québec API: %s", err)
            raise
        except asyncio.TimeoutError as err:
            _LOGGER.error("Timeout fetching data from Hydro-Québec API: %s", err)
            raise

    def get_current_state(self, events: list[dict[str, Any]]) -> str:
        """Determine the current state based on events."""
        now = datetime.now(timezone.utc)

        for event in events:
            if not event.get("fields"):
                continue

            fields = event["fields"]
            event_type = fields.get("type_evenement", "")
            
            # Parse start and end times
            try:
                start_str = fields.get("datedebut")
                end_str = fields.get("datefin")
                
                if not start_str or not end_str:
                    continue

                # Parse ISO format datetime strings
                start_time = datetime.fromisoformat(start_str.replace("Z", "+00:00"))
                end_time = datetime.fromisoformat(end_str.replace("Z", "+00:00"))

                # Check if current time is within event window
                if start_time <= now <= end_time:
                    # Map event types to states
                    event_lower = event_type.lower()
                    if "critique" in event_lower:
                        if "ancrage" in event_lower or "anchor" in event_lower:
                            return "Critical Anchor"
                        else:
                            return "Critical Peak"
                    elif "régulier" in event_lower or "régulière" in event_lower or "regular" in event_lower:
                        if "ancrage" in event_lower or "anchor" in event_lower:
                            return "Regular Anchor"
                        else:
                            return "Regular Peak"
                    elif "préchauffage" in event_lower or "pre-heat" in event_lower or "preheat" in event_lower:
                        return "Pre-heat"

            except (ValueError, KeyError) as err:
                _LOGGER.warning("Error parsing event data: %s", err)
                continue

        return "Normal"
