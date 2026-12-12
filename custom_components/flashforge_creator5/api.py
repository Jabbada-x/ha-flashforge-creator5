"""Client for the Creator 5 series local HTTP interface."""

import asyncio
from dataclasses import dataclass, field
import json
from typing import Any

from aiohttp import ClientError, ClientSession, ClientTimeout
from yarl import URL

from .const import MAX_PREHEAT_CELSIUS, MIN_PREHEAT_CELSIUS, PORT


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
    """Send authenticated LAN requests using Home Assistant's shared HTTP session."""

    session: ClientSession = field(repr=False)
    host: str
    serial: str = field(repr=False)
    check_code: str = field(repr=False)

    async def get_detail(self) -> dict[str, Any]:
        """Return a successful status response, including on firmware with a bad MIME type."""
        data = await self._post("/detail")
        detail = data.get("detail")
        if not isinstance(detail, dict) or not isinstance(detail.get("status"), str):
            raise PrinterError("Invalid printer status response")
        return detail

    async def set_nozzle_target(self, tool: int, target: int) -> None:
        """Change one toolhead and verify the printer reports the requested target."""
        if tool not in range(1, 5):
            raise ValueError("Toolhead must be T1 through T4")
        if type(target) is not int or (target != 0 and not MIN_PREHEAT_CELSIUS <= target <= MAX_PREHEAT_CELSIUS):
            raise PrinterError("Invalid manual preheat temperature")
        nozzle_targets = [-200] * 4
        nozzle_targets[tool - 1] = target
        detail = await self.get_detail()
        if detail["status"].strip().lower() != "ready":
            raise PrinterError(f"The printer must be idle before changing T{tool}")
        await self._post(
            "/control",
            payload={
                "cmd": "temperatureCtl_cmd",
                "args": {
                    "platform": -200,
                    "rightNozzle": -200,
                    "leftNozzle": -200,
                    "chamber": -200,
                    "nozzles": nozzle_targets,
                },
            },
        )
        for attempt in range(3):
            if attempt:
                await asyncio.sleep(0.5)
            targets = (await self.get_detail()).get("nozzleTargetTemps")
            if (
                isinstance(targets, list)
                and len(targets) == 4
                and type(targets[tool - 1]) in (int, float)
                and targets[tool - 1] == target
            ):
                return
        raise PrinterError(f"The printer did not confirm the requested T{tool} target")

    async def set_light(self, enabled: bool) -> None:
        """Change the chamber light and confirm its reported state."""
        status = "open" if enabled else "close"
        await self._post(
            "/control",
            payload={"cmd": "lightControl_cmd", "args": {"status": status}},
        )
        for attempt in range(3):
            if attempt:
                await asyncio.sleep(0.5)
            if (await self.get_detail()).get("lightStatus") == status:
                return
        raise PrinterError("The printer did not confirm the requested light state")

    async def _post(self, path: str, **fields: Any) -> dict[str, Any]:
        url = URL.build(scheme="http", host=self.host, port=PORT, path=path)
        try:
            async with self.session.post(
                url,
                json={"serialNumber": self.serial, "checkCode": self.check_code, **fields},
                timeout=ClientTimeout(total=5),
                allow_redirects=False,
            ) as response:
                if response.status in (401, 403):
                    raise InvalidAuth
                if response.status != 200:
                    raise PrinterError("Unexpected HTTP status from printer")
                data = await response.json(content_type=None)
        except (ClientError, asyncio.TimeoutError, json.JSONDecodeError, UnicodeError):
            raise PrinterError("Unable to communicate with printer") from None

        if not isinstance(data, dict):
            raise PrinterError("Invalid printer response")
        code = data.get("code")
        if code == 1:
            raise InvalidAuth
        if code == -2:
            raise LanModeDisabled
        if type(code) is not int or code != 0:
            raise PrinterError("Printer rejected the request")
        return data


def get_model(detail: dict[str, Any]) -> str:
    """Normalize the model name reported by the printer."""
    model = " ".join(str(detail.get("model", "")).split()).casefold()
    if model == "creator 5":
        return "Creator 5"
    if model == "creator 5 pro":
        return "Creator 5 Pro"
    raise UnsupportedModel
