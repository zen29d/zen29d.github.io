---
title: Home Assistant Tapo Integration over Remote
description: "Reading a remote Tapo H100 hub and its T310 sensors in Home Assistant through the Tapo cloud, no VPN needed."
date: 2026-12-04 22:00:00 +0530
categories: [Home Automation]
tags: [homeassistant, tapo, hacs]
image:
  path: /assets/images/tapo_remote/cover.png
  alt: Tapo cloud to Home Assistant, with the remote site, Tapo cloud and Home Assistant flow
---

I set up a Tapo H100 hub with a couple of T310 sensors on my Tapo cloud account. I pre-configured it with a Wi-Fi name (SSID), then moved it to a remote site with the same SSID, so it could connect directly. But Home Assistant's built-in TP-Link integration[^tplink] only talks to the hub on the local network, so I couldn't add it to HA.

A tunnel or VPN with a small Pi at the remote site would fix it. But the Tapo app shows the temperature from anywhere, so the cloud has it. Why not read it from there?

## Passthrough Says "Offline"

TP-Link has no public API. tplink-cloud-api[^cloudapi] logs in like the Android app and sends **passthrough** requests that the cloud relays to a device. Login worked, but every request came back with:

```json
{"error_code": -20571, "msg": "Device is offline"}
```

For every device, even the plug on my desk. The clue was `"accessPlatform": "IOT"` in the device list: current Tapo devices sit on TP-Link's newer IoT platform, which passthrough can't reach.

## The IoT Shadows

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

## The Integration

I wrapped it into a custom integration, **Tapo Remote (cloud)**[^repo]:

- Log in from the UI (two-step verification supported) and pick your sensors
- Each sensor becomes a device: temperature, humidity, battery, connectivity
- Read-only, polls every 5 minutes, standard library only
- Also T100 motion, T110 door and T300 leak (untested, I only own T310s)

![Tapo Remote integration page with two sensor devices](assets/images/tapo_remote/integration.png)
_The integration with both remote sensors as devices_

![Device page of a remote T310 sensor](assets/images/tapo_remote/device.png)
_A remote T310: temperature and humidity, plus battery and cloud connectivity_

![Options dialog with the sensor list and update interval](assets/images/tapo_remote/options.png){: w="500" }
_<kbd>Configure</kbd> picks the sensors and the update interval_

Install it from HACS as a custom repository[^hacs] (`https://github.com/zen29d/ha-tapo-remote`, type **Integration**), restart, then add **Tapo Remote (cloud)** under <kbd>Settings</kbd> > <kbd>Devices & services</kbd>.

> If HA can reach the hub on your network, use the built-in integration. It's local and instant.
{: .prompt-tip }

> This is an unofficial API. It signs requests with the Tapo app's key, and TP-Link can change it any day. Use it for your own devices.
{: .prompt-warning }

## Wrap Up

The code was the easy part. The real work was noticing that "offline" was lying, and that the old device list had only half the devices. Thanks to both projects that did the hard digging.

## References

[^tplink]: Home Assistant, [TP-Link Smart Home integration](https://www.home-assistant.io/integrations/tplink/)
[^cloudapi]: piekstra, [tplink-cloud-api](https://github.com/piekstra/tplink-cloud-api): Tapo cloud login and request signing (GPL-3.0)
[^shadows]: Aulig, [solaredge-tplink-control](https://github.com/Aulig/solaredge-tplink-control): IoT app server and device shadows
[^repo]: zen29d, [ha-tapo-remote](https://github.com/zen29d/ha-tapo-remote): the integration from this post
[^hacs]: HACS, [Custom repositories](https://hacs.xyz/docs/faq/custom_repositories/)
