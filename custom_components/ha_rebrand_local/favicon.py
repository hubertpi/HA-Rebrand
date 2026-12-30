"""Serve the native favicon from memory on the packaged frontend's static routes."""

import io
import logging
from dataclasses import dataclass
from hashlib import sha256

import hass_frontend
from aiohttp import web
from homeassistant.components.http.static import CachingStaticResource
from PIL import Image

from .branding import CompatibilityError

_LOGGER = logging.getLogger(__name__)


def make_ico(png: bytes) -> bytes:
    """Encode the same transparent square pixels used by the tab link."""
    output = io.BytesIO()
    with Image.open(io.BytesIO(png)) as image:
        image.save(output, format="ICO", sizes=[(n, n) for n in (16, 32, 48, 64)])
    return output.getvalue()


@dataclass
class FaviconHook:
    """Retain both static handlers for exact, ownership-aware cleanup."""

    routes: list[tuple[object, object, object]]

    def install(self):
        for route, _, handler in self.routes:
            route._handler = handler

    def restore(self):
        for route, original, handler in self.routes:
            if route.handler is handler:
                route._handler = original
            else:
                _LOGGER.warning("Another component replaced the static %s handler", route.method)


def prepare_favicon_hook(hass, ico: bytes) -> FaviconHook:
    """Inspect the existing routes immediately before synchronous installation."""
    resources = [
        resource
        for resource in hass.http.app.router.resources()
        if isinstance(resource, CachingStaticResource)
        and resource.canonical == "/static"
        and resource.get_info()["directory"] == hass_frontend.where() / "static"
    ]
    if len(resources) != 1:
        raise CompatibilityError("Cannot locate the packaged Home Assistant static resource")
    routes = [route for route in resources[0] if route.method in ("GET", "HEAD")]
    if len(routes) != 2 or any(route.handler != resources[0]._handle for route in routes):
        raise CompatibilityError("Unexpected Home Assistant static handlers")

    digest = sha256(ico).hexdigest()
    headers = {"Cache-Control": "no-store", "ETag": f'"{digest}"'}

    def wrap(original):
        async def handler(request):
            if request.match_info["filename"] != "icons/favicon.ico":
                return await original(request)
            # GET and HEAD use weak comparison. Stock file timestamps never
            # validate a generated image, even on the first request after setup.
            if any(tag.value in ("*", digest) for tag in request.if_none_match or ()):
                return web.Response(status=304, headers=headers)
            return web.Response(body=ico, content_type="image/x-icon", headers=headers)

        return handler

    return FaviconHook([(route, route.handler, wrap(route.handler)) for route in routes])
