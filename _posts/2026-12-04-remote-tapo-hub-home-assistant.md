---
title: Reading a Remote Tapo Hub Through Its Cloud API
description: "Reading a remote Tapo H100 hub and its T310 sensors in Home Assistant through the Tapo cloud, no VPN needed."
date: 2026-12-04 22:00:00 +0530
last_modified_at: 2026-12-29 16:00:00 +0530
categories: [Security, Protocol Research]
tags: [homeassistant, tapo, cloud-api, protocol-research, hacs]
image:
  path: /assets/images/tapo_remote/cover.png
  alt: Tapo cloud to Home Assistant, with the remote site, Tapo cloud and Home Assistant flow
---

I set up a Tapo H100 hub with a couple of T310 sensors on my Tapo cloud account. I pre-configured it with a Wi-Fi name (SSID), then moved it to a remote site with the same SSID, so it could connect directly. But Home Assistant's built-in TP-Link integration[^tplink] only talks to the hub on the local network, so I couldn't add it to HA.

A tunnel or VPN with a small Pi at the remote site would fix it. But the Tapo app shows the temperature from anywhere, so the cloud has it. Why not read it from there?

## Passthrough says "offline"

TP-Link has no public API. tplink-cloud-api[^cloudapi] logs in like the Android app and sends **passthrough** requests that the cloud relays to a device. Login worked, but every request came back with:

```json
{"error_code": -20571, "msg": "Device is offline"}
```

For every device, even the plug on my desk. The clue was `"accessPlatform": "IOT"` in the device list: current Tapo devices sit on TP-Link's newer IoT platform, which passthrough can't reach.

## The IoT shadows

Another project[^shadows] had hit the same wall with Tapo plugs and used an **IoT app server** instead, with the same login token:

| Endpoint | Gives |
|---|---|
| `GET /v1/things` | all devices, hub sensors included, with an online flag |
| `GET /v1/things/shadows` | each device's last reported state |

The shadow had exactly what I wanted:

```json
{"current_temp": 18.6, "current_humidity": 68, "at_low_battery": false}
```

One catch: the shadow has no timestamp. My second sensor showed 24.4 °C, which was my indoor temperature from before it moved. So when the cloud marks a sensor offline, HA shows **unavailable**, never an old number.

## The trust boundary

![Remote Tapo Hub trust and data flow: Home Assistant authenticates with TP-Link, stores the session locally, and reads metadata and shadow state from the IoT app server.](/assets/images/tapo_remote/data-flow.svg)

Home Assistant never contacts the remote H100. The hub and its sensors report to TP-Link, then the integration reads that cloud copy over TLS. That removes the remote Pi or VPN, but it makes TP-Link's availability and undocumented API part of the system.

The account email, password, selected sensor IDs and refreshed session tokens live in Home Assistant's config entry. The integration does not add another encryption layer, so the Home Assistant configuration directory and backups are credential-bearing data. The app signing keys in the source identify the Android client; they are not my Tapo account credentials.

After authentication, device operations are limited to `GET /v1/things` and `GET /v1/things/shadows`. Diagnostics remove the account, session, selected IDs and device names. They retain supported sensor readings, model, firmware and online state, so I still check the file before sharing it.

## The integration

I wrapped it into a custom integration, **Remote Tapo Hub**[^repo]. The current `1.0.2` release keeps the internal `tapo_remote` domain unchanged, so the public rename does not replace existing config entries, devices or entities:

- Log in from the UI (two-step verification supported) and pick your sensors
- Each sensor becomes a device: temperature, humidity, battery, connectivity
- Read-only, polls every 5 minutes, standard library only

What I observed and what I inferred are different:

| Hardware | Status | Basis |
| --- | --- | --- |
| H100 with T310 | Tested | Two physical T310 sensors on my account |
| T315 | Inferred | Uses the same temperature and humidity state fields |
| T100, T110 and T300 | Inferred | Entity mapping follows their reported cloud/local-protocol fields |
| H200 with child sensors | Inferred | The API lists child sensors independently of the hub model |

![Remote Tapo Hub integration page with two sensor devices](/assets/images/tapo_remote/integration.png)
_The integration with both remote sensors as devices_

![Device page of a remote T310 sensor](/assets/images/tapo_remote/device.png)
_A remote T310: temperature and humidity, plus battery and cloud connectivity_

![Options dialog with the sensor list and update interval](/assets/images/tapo_remote/options.png){: w="500" }
_<kbd>Configure</kbd> picks the sensors and the update interval_

Install it from HACS as a custom repository[^hacs] (`https://github.com/zen29d/ha-tapo-remote`, type **Integration**), restart, then add **Remote Tapo Hub** under <kbd>Settings</kbd> > <kbd>Devices & services</kbd>. Existing installations can update directly to [`1.0.2`][^release] without removing or reconfiguring the integration.

> If HA can reach the hub on your network, use the built-in integration. It's local and instant.
{: .prompt-tip }

> This is an unofficial API. It signs requests with the Tapo app's key, and TP-Link can change it any day. Use it for your own devices.
{: .prompt-warning }

## What remains uncertain

The useful result was finding that "offline" described the old passthrough route, not the device. The IoT shadow provides the remote reading, but no timestamp, so cloud `offline` must win over a cached value.

I have tested H100 and T310 only. The other model mappings need reports from physical devices, and TP-Link can change the login or shadow schema without notice. Those are the two things worth watching next.

## References

[^tplink]: Home Assistant, [TP-Link Smart Home integration](https://www.home-assistant.io/integrations/tplink/)
[^cloudapi]: piekstra, [tplink-cloud-api](https://github.com/piekstra/tplink-cloud-api): Tapo cloud login and request signing (GPL-3.0)
[^shadows]: Aulig, [solaredge-tplink-control](https://github.com/Aulig/solaredge-tplink-control): IoT app server and device shadows
[^repo]: zen29d, [ha-tapo-remote](https://github.com/zen29d/ha-tapo-remote): the integration from this post
[^hacs]: HACS, [Custom repositories](https://hacs.xyz/docs/faq/custom_repositories/)
[^release]: zen29d, [Remote Tapo Hub 1.0.2](https://github.com/zen29d/ha-tapo-remote/releases/tag/1.0.2)
