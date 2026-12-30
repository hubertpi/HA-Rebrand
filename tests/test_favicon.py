"""Exercise the packaged frontend's real static resource without authentication."""

import io
import re
from dataclasses import replace
from types import SimpleNamespace

import hass_frontend
import jinja2
import pytest
from aiohttp.test_utils import TestClient, TestServer
from homeassistant.exceptions import ConfigEntryError
from PIL import Image

from custom_components.ha_rebrand_local import async_setup_entry, async_unload_entry
from custom_components.ha_rebrand_local.branding import BrandedTemplate, load_branding
from custom_components.ha_rebrand_local.const import DOMAIN

PATH = "/static/icons/favicon.ico"
OTHER = "/static/icons/favicon-192x192.png"


@pytest.fixture
def configured(tmp_path, png):
    folder = tmp_path / DOMAIN
    folder.mkdir()
    (folder / "tab.png").write_bytes(png)
    return SimpleNamespace(options={"favicon": "tab.png"})


async def test_native_public_favicon_and_validators(login_harness, configured):
    hass, _, app = login_harness
    async with TestClient(TestServer(app)) as client:
        stock = await client.get(PATH)
        stock_bytes = await stock.read()
        other = await (await client.get(OTHER)).read()
        await async_setup_entry(hass, configured)
        response = await client.get(
            PATH,
            headers={
                "If-None-Match": stock.headers["ETag"],
                "If-Modified-Since": stock.headers["Last-Modified"],
            },
        )
        assert response.status == 200
        assert response.content_type == "image/x-icon"
        assert response.headers["Cache-Control"] == "no-store"
        etag = response.headers["ETag"]
        data = await response.read()
        assert data != stock_bytes
        with Image.open(io.BytesIO(data)) as image:
            assert image.format == "ICO"
            assert image.ico.sizes() == {(n, n) for n in (16, 32, 48, 64)}
            assert image.getpixel((32, 32)) == (20, 100, 200, 255)
        head = await client.head(PATH)
        assert head.content_length == len(data)
        assert head.headers["ETag"] == etag
        assert await head.read() == b""
        for value in [etag, f'"old", W/{etag}', "*"]:
            cached = await client.get(PATH, headers={"If-None-Match": value})
            assert cached.status == 304
            assert cached.headers["ETag"] == etag
            assert await cached.read() == b""
        assert await (await client.get(PATH + "?v=1")).read() == data
        assert await (await client.get(OTHER)).read() == other
        assert (await client.get(PATH + ".missing")).status == 404
        assert (await client.post(PATH)).status == 405
        await async_unload_entry(hass, configured)
        restored = await client.get(PATH, headers={"If-None-Match": etag})
        assert await restored.read() == stock_bytes
        assert restored.headers["Cache-Control"] == stock.headers["Cache-Control"]
        assert (await client.head(PATH)).headers["ETag"] == stock.headers["ETag"]


async def test_reload_changes_both_sources_then_disables(login_harness, configured, tmp_path):
    hass, _, app = login_harness
    stock = (hass_frontend.where() / PATH.lstrip("/")).read_bytes()
    async with TestClient(TestServer(app)) as client:
        old_tag = '"old"'
        old_url = None
        for color in [(20, 100, 200, 255), (200, 100, 20, 255)]:
            Image.new("RGBA", (12, 8), color).save(tmp_path / DOMAIN / "tab.png")
            await async_setup_entry(hass, configured)
            response = await client.get(PATH, headers={"If-None-Match": old_tag})
            assert response.status == 200
            assert response.headers["ETag"] != old_tag
            old_tag = response.headers["ETag"]
            with Image.open(io.BytesIO(await response.read())) as icon:
                assert icon.getpixel((0, 0))[3] == 0
                assert icon.getpixel((32, 32)) == color
            url = hass.data[DOMAIN].mobile.favicon_url
            assert url != old_url
            old_url = url
            for page in ["/auth/authorize", "/", "/lovelace"]:
                html = await (await client.get(page)).text()
                assert re.findall(r'<link rel="icon"[^>]+href="([^"]+)"', html) == [url]
                assert PATH not in html
                assert html.index(url) < html.index("<script")
            with Image.open(io.BytesIO(await (await client.get(url)).read())) as tab:
                assert tab.getpixel((32, 32)) == color
            await async_unload_entry(hass, configured)
            assert await (await client.get(PATH)).read() == stock
        for options in [{"favicon": ""}, {**configured.options, "enabled": False}]:
            entry = SimpleNamespace(options=options)
            await async_setup_entry(hass, entry)
            assert await (await client.get(PATH)).read() == stock
            await async_unload_entry(hass, entry)


def test_launch_failure_keeps_versioned_link_on_repeated_renders(tmp_path):
    original = jinja2.Template(f'<head><link rel="icon" href="{PATH}"></head><body>changed</body>')
    wrapper = BrandedTemplate(
        original, replace(load_branding(str(tmp_path), {}), favicon="/api/example.png")
    )
    for _ in range(2):
        result = wrapper.render()
        assert 'href="/api/example.png"' in result
        assert PATH not in result
        assert "<body>changed</body>" in result


async def test_static_handler_ownership(login_harness, configured):
    hass, view, app = login_harness
    route = next(
        r for r in app.router.routes() if r.resource.canonical == "/static" and r.method == "GET"
    )
    original = view.get_template()
    await async_setup_entry(hass, configured)

    async def third_party(request):
        raise AssertionError

    route._handler = third_party
    await async_unload_entry(hass, configured)
    assert route.handler is third_party
    with pytest.raises(ConfigEntryError, match="static handlers"):
        await async_setup_entry(hass, configured)
    assert view._template_cache is original
    assert DOMAIN not in hass.data
