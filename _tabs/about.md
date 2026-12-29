---
# the default layout is 'page'
icon: fas fa-info-circle
order: 4
---

Hi, I'm **zen**.

**Binary Panda** is where I document security research, electronics, and the systems where software meets hardware. I like getting below the interface: diffing a security patch, decoding a loader, tracing an undocumented protocol, or wiring a display to a Raspberry Pi.

## Security research

I work on vulnerability research, malware analysis, detection engineering, and vulnerability prioritization. I also examine what changes when an AI agent can act through tools instead of only returning text.

- [Doom's December: One .. too many in IIS](/posts/dooms-december-cve-2026-105519/) follows an exploited IIS vulnerability from its binary patch to the malformed request.
- [The Silent Leak](/posts/silent-leak-ai-agent-credentials/) examines how credentials cross agent, tool, transcript, and sharing boundaries.
- [CISA KEV Is a Starting Point, Not a Patch Queue](/posts/cisa-kev-starting-point-not-patch-queue/) explains the limits behind [`cisakev`](https://github.com/zen29d/cisakev), my local KEV watcher and search tool.
- [NetSupport RAT](/posts/netsupport-rat/) decodes a multi-stage loader and extracts its URLs and indicators.

## Electronics and connected systems

I build with Raspberry Pi, displays, sensors, Bluetooth, and connected devices. Home Assistant is one place these projects end up; the work is in the hardware integration, protocol investigation, and local control.

| Project | What it explores |
|---|---|
| [HAOS Pi LCD Dashboard](https://github.com/zen29d/haos-pi-lcd-dashboard) | An SPI display, early boot screen, and 3D-printed 1U rack enclosure for a Raspberry Pi |
| [QN Smart Scale](https://github.com/zen29d/ha-qn-smart-scale) | Local Bluetooth communication with a body scale and multi-person measurement handling |
| [Remote Tapo Hub](https://github.com/zen29d/ha-tapo-remote) | An undocumented cloud protocol for reading sensors at a remote site |

## Home lab

My lab is where the two areas meet: Proxmox and Raspberry Pi hardware, network segmentation, isolated analysis environments, IDS, and log pipelines. It gives me a place to build, break, and observe systems without treating production as a test bench.

## Say hi

Find me on [GitHub](https://github.com/zen29d) and [LinkedIn](https://www.linkedin.com/in/zen29d), or leave a comment under any post.
