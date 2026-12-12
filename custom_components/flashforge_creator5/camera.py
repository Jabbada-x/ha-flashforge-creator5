"""Proxy the printer's local MJPEG camera through Home Assistant."""

from asyncio import timeout

from aiohttp import ClientError, ClientTimeout, web
from yarl import URL

from homeassistant.components.camera import Camera
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import (
    async_aiohttp_proxy_stream,
    async_get_clientsession,
)
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import PrinterCoordinator
from .const import CONF_MODEL, DOMAIN

_CAMERA_TIMEOUT = ClientTimeout(total=None, connect=5, sock_read=5)
_MAX_FRAME_BYTES = 8 * 1024 * 1024


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry[PrinterCoordinator],
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add the printer camera."""
    async_add_entities([PrinterCamera(entry)])


class PrinterCamera(Camera):
    """Serve the live stream and single JPEG frames."""

    _attr_has_entity_name = True
    _attr_translation_key = "printer_camera"

    def __init__(self, entry: ConfigEntry[PrinterCoordinator]) -> None:
        super().__init__()
        self._url = URL.build(
            scheme="http", host=entry.data[CONF_HOST], port=8080, path="/",
            query={"action": "stream"},
        )
        self._attr_unique_id = f"{entry.unique_id}_camera"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id)},
            manufacturer="FlashForge",
            model=entry.data[CONF_MODEL],
            name=entry.title,
        )

    async def async_camera_image(
        self, width: int | None = None, height: int | None = None
    ) -> bytes | None:
        """Read a bounded JPEG frame from the stream."""
        try:
            async with timeout(8), async_get_clientsession(self.hass).get(
                self._url, timeout=_CAMERA_TIMEOUT, allow_redirects=False
            ) as response:
                if response.status != 200:
                    return None
                frame = bytearray()
                start = -1
                async for chunk in response.content.iter_chunked(65536):
                    previous_size = len(frame)
                    frame.extend(chunk)
                    search_from = max(0, previous_size - 1)
                    if start < 0:
                        start = frame.find(b"\xff\xd8", search_from)
                    if start >= 0:
                        end = frame.find(b"\xff\xd9", max(start + 2, search_from))
                        if end >= 0:
                            return bytes(frame[start : end + 2])
                    if len(frame) >= _MAX_FRAME_BYTES:
                        return None
        except (ClientError, TimeoutError):
            return None
        return None

    async def handle_async_mjpeg_stream(self, request: web.Request) -> web.StreamResponse:
        """Relay MJPEG with the printer's multipart boundary intact."""
        try:
            response = await async_get_clientsession(self.hass).get(
                self._url, timeout=_CAMERA_TIMEOUT, allow_redirects=False
            )
        except (ClientError, TimeoutError) as err:
            raise web.HTTPBadGateway() from err
        async with response:
            if response.status != 200 or response.content_type != "multipart/x-mixed-replace":
                raise web.HTTPBadGateway()
            return await async_aiohttp_proxy_stream(
                self.hass, request, response.content, response.headers.get("Content-Type")
            )
