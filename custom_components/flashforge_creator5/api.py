"""Client for the Creator 5 series local status endpoint."""

import asyncio
from dataclasses import dataclass, field
import json
from typing import Any

from aiohttp import ClientError, ClientSession, ClientTimeout
from yarl import URL

from .const import PORT


class PrinterError(Exception):
    """The printer could not be reached or returned an unexpected response."""


class InvalidAuth(PrinterError):
    """The printer rejected its serial number or check code."""


class LanModeDisabled(PrinterError):
    """The printer requires LAN mode."""


class UnsupportedModel(PrinterError):
    """The response did not identify a Creator 5 series printer."""


@dataclass(frozen=True)
class PrinterClient:
    """Read printer status using Home Assistant's shared HTTP session."""

    session: ClientSession = field(repr=False)
    host: str
    serial: str = field(repr=False)
    check_code: str = field(repr=False)

    async def get_detail(self) -> dict[str, Any]:
        """Return a successful status response, including on firmware with a bad MIME type."""
        url = URL.build(scheme="http", host=self.host, port=PORT, path="/detail")
        try:
            async with self.session.post(
                url,
                json={"serialNumber": self.serial, "checkCode": self.check_code},
                timeout=ClientTimeout(total=5),
                allow_redirects=False,
            ) as response:
                if response.status in (401, 403):
                    raise InvalidAuth
                if response.status != 200:
                    raise PrinterError("Unexpected HTTP status from printer")
                data = await response.json(content_type=None)
        except (ClientError, asyncio.TimeoutError, json.JSONDecodeError, UnicodeError):
            raise PrinterError("Unable to read printer status") from None

        if not isinstance(data, dict):
            raise PrinterError("Invalid printer response")
        code = data.get("code")
        if code == 1:
            raise InvalidAuth
        if code == -2:
            raise LanModeDisabled
        detail = data.get("detail")
        if code != 0 or not isinstance(detail, dict) or not isinstance(detail.get("status"), str):
            raise PrinterError("Invalid printer status response")
        return detail


def get_model(detail: dict[str, Any]) -> str:
    """Normalize the model name reported by the printer."""
    model = " ".join(str(detail.get("model", "")).split()).casefold()
    if model == "creator 5":
        return "Creator 5"
    if model == "creator 5 pro":
        return "Creator 5 Pro"
    raise UnsupportedModel
