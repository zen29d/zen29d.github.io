---
title: My Weight, Without the Subscription Crap
description: "Reading a QN-based Bluetooth scale locally in Home Assistant: weigh-ins per person, impedance, and body estimates, with no app or cloud."
date: 2026-12-13 18:15:00 +0530
categories: [Home Automation]
tags: [homeassistant, bluetooth, hacs]
image:
  path: /assets/images/qn_scale/cover.jpg
  alt: A scale app with a big subscription card first and the weight second, the subscription crossed out, next to a scale that simply shows the weight
---

These days we hardly own anything that simply works. A company's first goal is the subscription, and the actual functionality comes second. When I installed the app for my HealthifyMe Smart Scale, the first thing it showed me was a subscription. My weight came second. So I thought, this is crap.

Well, I could write down my weight every time. But I have Home Assistant, so why not?

So I added an integration for it, **QN Smart Scale**[^repo]. It works over local Bluetooth and handles multiple people on one scale.

## What's Inside

Home Assistant's Bluetooth scanner showed the scale as `QN-Scale`. QN (Qingniu, also sold as Yolanda) makes the chip and firmware in many budget smart scales, and this is one of them.

Many Bluetooth sensors just broadcast their readings. This one doesn't: its broadcast only says "I'm here". To get a weight, HA has to connect while someone stands on it, configure it and read what it sends back. And it's only awake for about a minute.

## How Scale Works

Once connected:

1. The scale repeats an info packet until it's configured
2. HA sends the display unit (kg or lb) and the time
3. The scale confirms and streams measurement packets

Each measurement packet is 11 bytes, with no field names, just fixed positions:

| Bytes | Meaning |
|---|---|
| `10 0b ff` | packet type and length |
| 2 | weight in 0.01 kg (`1c 48` = 7240 = 72.40 kg) |
| 1 | state: `00` settling, `11` measuring, `01` final |
| 2 + 2 | two impedance values (Ω) |
| 1 | checksum |

It's a live stream: settling while you step on, a few seconds of measuring, then the final reading repeated until you step off. The integration turns that into a single weigh-in: it waits for eight identical final packets, takes the median impedance and records it once.

A few things about the hardware shaped the integration. The scale sleeps until someone steps on it, stays awake for about a minute, then goes back to sleep. Every time it wakes it sends exactly the same broadcast, and HA's Bluetooth layer only tells an integration when a broadcast changes, so a second weigh-in a few minutes later can look like old news. The integration also watches when the scale was last seen, so it catches every wake-up.

Its Bluetooth signal is weak, too. My Home Assistant box sometimes saw it at only -80 dBm, and some connections failed before the scale went back to sleep. The scale's *Last session* sensor shows what happened each time (`connecting`, `connect failed (RSSI -80)`, `weighed 72.40 kg`). If it fails often, move the scale closer or put an ESPHome proxy near it.

## Why Not the Existing One

There is a community integration, qn_scale_ble[^qnble], and it helped me understand the protocol. But it wasn't a fit:

- It pins an older Bluetooth library (bleak < 3) than current HA ships
- It installs its protocol library from a moving git branch
- It sets the scale to pounds, while I wanted kilograms

The protocol is small, so a clean integration on HA's own Bluetooth stack was simpler. That also means ESPHome Bluetooth proxies[^proxy] work, so the scale doesn't need to be near the HA box.

## One Scale, Many People

A scale can't tell people apart, it only knows a weight. So each weigh-in lands on the scale first, then goes to a person.

By default you choose: the phone gets a notification with a button per person, or you pick someone in the scale's *Assigned to* selector. If you pick the wrong person, pick the right one and the first person gets their previous reading back.

![Phone notification: Weigh-in, weight in kg, who was it?](assets/images/qn_scale/notification.png){: w="500" }
_The weigh-in notification; long-press it for a button per person (weight blurred)_

Automatic assignment is optional and strict. It only assigns when exactly one person's last weight is within 2 kg. With two people of similar weight, or nobody close, it asks. I kept it strict because a wrong guess ends up in someone's history without anyone noticing.

Each person is their own device with Weight, Impedance and Last weigh-in, so per-person graphs are easy.

![QN Smart Scale integration page with the scale and two people as devices](assets/images/qn_scale/integration.png)
_The scale and each person are separate devices_

Add people under <kbd>Configure</kbd>, which also holds the auto-assignment setting:

![Profiles menu: add, edit and remove people, auto-assignment](assets/images/qn_scale/options.png){: w="500" }
_<kbd>Configure</kbd> manages the people on the scale_

## Is the Impedance Real?

The metal pads measure body impedance, the resistance to a tiny current, through bare feet. Each packet has two values. On this scale they're within a few ohms of each other and swap order every time, so they look like two readings of the same thing. A scale that measures at two frequencies would show the second value consistently lower. The integration shows one value, the average.

To check it wasn't a made-up number, I stood on it with one foot in a sock, then swapped feet. Both times the scale reported no impedance. Barefoot, it came back.

## Body Fat, BMI and BMR

The app shows body fat, muscle, water and more, but none of it comes from the scale. It sends weight and impedance, and the app does the maths with your height, age and sex.

Give a person their details and the integration does the same:

| Sensor | Needs | Formula |
|---|---|---|
| BMI | height | weight / height² |
| Fat-free mass, Body fat | height, sex | NHANES III[^sun] |
| BMR (resting kcal/day) | height, sex, birth year | Mifflin-St Jeor[^mifflin] |

Birth year is optional. Only BMR uses age; without it, the person is treated as an adult.

![A person's sensors: BMI, body fat and fat-free mass estimates, impedance, weight](assets/images/qn_scale/person.png){: w="450" }
_One person's sensors after a barefoot weigh-in, personal values blurred (no birth year, so no BMR)_

> These are estimates. The body-fat equation was built with hand-to-foot impedance, while a scale like this reads foot to foot, mostly your legs. It's most useful for following your own trend over a few weeks.
{: .prompt-warning }

## Other Scales

Plenty of scales use the QN chip. Some will just work, others use a different layout or 0.1 kg steps. So the integration records everything a scale sends: its Bluetooth layout and every packet. If it doesn't recognise a scale, it doesn't send it anything and just records. <kbd>Download diagnostics</kbd> gives you that raw data with the MAC address blanked out, so you can attach it to an issue.

## Install

Install from HACS as a custom repository[^hacs] (`https://github.com/zen29d/ha-qn-smart-scale`, type **Integration**), restart, then step on the scale: HA discovers it and offers to add it.

> The scale talks to one device at a time. Close the HealthifyMe app first, or it may win the connection.
{: .prompt-tip }

## Wrap Up

Every weigh-in now shows up in HA within a few seconds, with a notification asking who it was. I've only tested it with my own scale, so if you have another QN scale, the diagnostics download is the most useful thing you can send me.

## References

[^repo]: zen29d, [ha-qn-smart-scale](https://github.com/zen29d/ha-qn-smart-scale): the integration from this post
[^qnble]: BHSPitMonkey, [qn_scale_ble](https://github.com/BHSPitMonkey/qn_scale_ble): community QN scale integration
[^proxy]: ESPHome, [Bluetooth Proxy](https://esphome.io/components/bluetooth_proxy.html)
[^sun]: Sun SS et al., "Development of bioelectrical impedance analysis prediction equations for body composition with the use of a multicomponent model for use in epidemiologic surveys", *Am J Clin Nutr* 2003;77:331-340
[^mifflin]: Mifflin MD et al., "A new predictive equation for resting energy expenditure in healthy individuals", *Am J Clin Nutr* 1990;51:241-247
[^hacs]: HACS, [Custom repositories](https://hacs.xyz/docs/faq/custom_repositories/)
