# Changelog

## 0.1.13

- Serve the configured favicon at Home Assistant's native favicon URL as a
  multi-size ICO. Restore the original handlers on disable or unload.
- Put the content-hashed PNG link before scripts in the dashboard and branded
  login HTML. Keep that link if launch screen customization fails at runtime.
- Leave the service worker, push subscriptions and notification handling unchanged.

## 0.1.12

- Suppress HTML5 notifications' default secondary icon using a transparent PNG,
  preventing Chrome's origin-letter fallback when no icon is supplied.
- Preserve explicit notification icons, pictures, actions, URLs and badges.
- Use the configured favicon as a white status-bar badge with transparent
  cutouts; preserve the working installed-app branding.
- Restore owned notification defaults and hooks on disable or removal.

## 0.1.11

- Remove all HTML5 notification overrides and badge generation added in 0.1.8.
- Restore Home Assistant's own notification defaults and payload handling.
- Preserve the working installed-app icon generation from 0.1.10.
- Restart Home Assistant after updating to clear the previous in-memory hooks.

## 0.1.10

- Give installed app and Apple touch icons an opaque contrasting background so
  transparent white artwork stays visible on Android notification app icons.
- Add a separate maskable app icon with safe padding for Android launcher shapes.
- Keep favicon, loading-logo and small notification-badge transparency intact.
- Includes 0.1.9's removal of the unwanted large notification image from 0.1.8.
- Existing shortcuts may need removal and recreation to refresh cached app icons.

## 0.1.9

- Limit HTML5 notification customization to the small Android badge.
- Remove the additional large notification image introduced in 0.1.8.
- Preserve HA's original large-icon defaults and all explicit notification images.

## 0.1.8

- Apply configured branding to HTML5 notification icons and Android status-bar
  badges automatically, including existing notification automations.
- Generate white badges with transparent cutouts and remove flat backgrounds
  from opaque source artwork to avoid solid notification blocks.
- Preserve explicit notification artwork, support HTML5 loading before or after
  HA Rebrand, and restore owned defaults and hooks on disable or removal.

## 0.1.7

- Add configurable Android/installed-web-app branding through HA's native
  manifest name and icon helpers, with 192 and 512 pixel PNGs.
- Serve browser, touch and app icons as same-origin PNG URLs with content hashes
  for mobile compatibility and cache invalidation.
- Allow a separate Android/web app icon; default to the configured favicon,
  then the loading logo. Preserve image proportions with square padding.
- Restore prior manifest fields on disable/removal and document shortcut recreation.

## 0.1.6

- Apply the configured brand name to the login browser tab title.
- Escape title text safely and preserve login logo placement after title changes.
- Keep the stock title when login branding is disabled or removed.

## 0.1.5

- Apply the configured favicon to the login page as well as the main frontend.
- Preserve the stock login header logo when only a favicon is configured.
- Restore the stock login favicon when login branding is disabled or removed.

## 0.1.4

- Add independently configurable login branding, welcome text, light/dark PNGs,
  and logo width, defaulting to the loading logos and the heading Welcome.
- Preserve the existing static login route, auth bootstrap scripts, credential
  handling, MFA prompts, and authentication API routes.
- Restore both presentation hooks when disabled or removed.
- Add isolated DOM tests for heading updates, MFA preservation, safe text,
  component text-node identity, observer cleanup, and repeated rendering.

## 0.1.3

- Add a loading logo width setting from 96 to 800 pixels.
- Increase custom logos to a 320-pixel default width, preserving their natural
  proportions instead of fitting wide wordmarks into a 96 by 96 pixel box.
- Scale logos down on small screens and keep them above the centered name.
- Apply the larger default to existing settings without a migration.

## 0.1.2

- Add a dedicated HA Rebrand icon with standard and high-resolution PNGs for
  Home Assistant's native integration branding.
- Publish versioned GitHub releases after tests pass on main, so HACS can show
  release numbers instead of commit hashes.
- Add complete installation, image setup, updates, removal, and troubleshooting
  instructions, with an AI-generated notice at the top of the README.
- Keep the loading logo centered above the brand name from 0.1.1.

## 0.1.1

- Center the loading logo above the brand name on all screen sizes.

## 0.1.0

- Initial loading screen, name and favicon customization with native options.
- Validated local PNG files, no remote scripts, and reversible template cleanup.
