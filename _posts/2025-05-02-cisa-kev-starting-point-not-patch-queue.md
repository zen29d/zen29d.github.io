---
title: "CISA KEV Is a Starting Point, Not a Patch Queue"
description: "I built a small CISA KEV watcher, SQLite catalog and CLI. It catches changes in known exploitation, but the final patch order still belongs to the environment."
date: 2025-05-02 20:00:00 +0530
last_modified_at: 2026-12-29 12:00:00 +0530
categories: [Security]
tags: [cisa-kev, vulnerability-management, threat-intelligence, python, sqlite]
image:
  path: /assets/images/cisa-kev-starting-point/cover-v3.png
  alt: "CISA KEV: Starting Point, Not a Patch Queue, above records flowing into a local database and notification and search paths"
---

The [CISA Known Exploited Vulnerabilities catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) answers one useful question: which published vulnerabilities have reliable evidence of exploitation in the wild? I wanted that change signal without checking a web page every morning, so I built a watcher around the public feed.

The result is [`cisakev`](https://github.com/zen29d/cisakev): a Python watcher, a local SQLite catalog, a CLI, webhook notifications and an experimental web search page. It tells me when CISA adds an entry and lets me search what was already there. It does not know which assets I own, which ones face the internet, or what breaking a patch would cost. That is why KEV is an input to a patch queue, not the queue itself.

> **Project note, 2026-12-27:** I wrote this retrospective on 2026-12-27 and dated it 2025-05-02 to match the original project's completion. It describes the `1.1.1_alpha` code available at that milestone, not the later rebuild. The [May 2025 source snapshot](https://github.com/zen29d/cisakev/tree/8e6b18b) preserves the code discussed here.

## What the catalog says

CISA does not add a CVE merely because it is severe or has a public proof of concept. [Binding Operational Directive 22-01](https://www.cisa.gov/news-events/directives/bod-22-01-reducing-significant-risk-known-exploited-vulnerabilities) gives three inclusion conditions:

1. The vulnerability has a CVE ID.
2. Reliable evidence shows active exploitation in the wild.
3. A clear remediation action exists, such as a vendor update or mitigation.

The directive makes remediation deadlines binding for US federal civilian agencies. CISA also urges other organizations to prioritize the catalog, but that recommendation does not make every environment identical.

A KEV record carries the fields I need for a first decision: CVE ID, vendor, product, date added, description, required action, due date, known ransomware use and notes. It does not carry my asset inventory or business context.

## The change I wanted to see

The feed is cumulative. Downloading it tells me the current state; comparing it with the last download tells me what changed.

![Flow diagram of the original CISA KEV tracker: the feed is compared with a previous snapshot, first runs save a baseline, additions pass through a product filter to a webhook, and SQLite supports CLI and web searches.](/assets/images/cisa-kev-starting-point/workflow.svg)

The first-run rule matters. An empty state makes every existing CVE look new. The watcher therefore saves the catalog and sends nothing when no previous snapshot exists. On later runs it compares the `cveID` sets and sends only additions.

I kept a standalone watcher under `simple/` for cron jobs. The packaged version adds SQLite storage, richer terminal output and a background watcher. Both paths use the same basic state transition: fetch, compare, save, notify.

## A local catalog instead of another browser tab

The packaged tool stores the feed metadata and vulnerability records in SQLite. That makes routine questions cheap:

```bash
pip install .
cisakev db --download
cisakev list --vendor microsoft --year 2023+ --limit 10
cisakev export --cve CVE-2025 --output export --format csv --limit all
```

The CLI can filter by CVE text, vendor and year range. It can export CSV or JSON for a ticket, spreadsheet or another analysis step. `cisakev db --update` refreshes the database and prints newly added entries.

The web page is deliberately a smaller experiment. It reads the same SQLite records and accepts fielded searches such as `vendor:Microsoft` or `product:*Office*`. I still treat the CLI and the feed files as the useful research artifacts; a local dashboard is convenient, but it does not improve the evidence.

## Notifications without the whole catalog

Webhook configuration is a short `name=url` file:

```ini
Slack=https://hooks.slack.com/services/XXX/YYY/ZZZ
Teams=https://example.webhook.office.com/XXX
```

The standalone watcher can run hourly:

```cron
0 * * * * /usr/bin/python3 /opt/cisakev/simple/cisa_kev_watcher.py
```

For a long-running process, the packaged CLI has a watcher interval:

```bash
cisakev watcherd --start --interval 3600
```

The notification includes the CVE ID, vendor, product, vulnerability name, short description, date added and CISA notes. It is enough to begin triage without copying the complete catalog into chat.

I also added a product list with blacklist and whitelist modes. A blacklist suppresses products I know are irrelevant. A whitelist sends only entries matching known vendors or products. This reduces noise, but it creates a maintenance obligation: an incomplete whitelist can hide a product that entered the estate yesterday.

## Where KEV stops

A KEV match raises urgency because exploitation is observed. It still cannot answer the questions that decide my order of work.

| Question | In the KEV feed? | Needed for my queue? |
| --- | --- | --- |
| Has exploitation been observed? | Yes | Yes |
| What remediation does CISA list? | Yes | Yes |
| Do I run the affected product and version? | No | Yes |
| Is the asset internet-facing or otherwise reachable? | No | Yes |
| What business function depends on it? | No | Yes |
| Is a mitigation already enforced? | No | Yes |
| Can I test and deploy the fix safely today? | No | Yes |

My operational sequence is therefore:

1. Detect the new KEV entry.
2. Match its vendor, product and affected versions against inventory.
3. Check exposure and existing controls.
4. Read the vendor guidance and CISA's required action.
5. Set the remediation order from exploit evidence and local consequence.
6. Verify the fix or mitigation after deployment.

CISA's own vulnerability-management guidance makes the same separation: use KEV and other threat intelligence for observed exploitation, then combine that with asset criticality and a prioritization method such as [Stakeholder-Specific Vulnerability Categorization](https://www.cisa.gov/stakeholder-specific-vulnerability-categorization-ssvc).

## What the KEV signal cannot prove

A new KEV entry means CISA has accepted reliable evidence of exploitation in the wild. It does not prove exploitation occurred in my network. A webhook is not an incident alert, and a missing CVE is not evidence that a vulnerability is safe.

The watcher also has clear technical boundaries:

- Feed fields are accepted as published; there is no schema validation layer.
- New CVE IDs are detected, but corrections to an existing record are not highlighted separately.
- Product filters use text matching, not a normalized software inventory.
- Webhook endpoints are secrets in configuration files and need filesystem protection.
- The Flask page is a local research interface, not an authenticated service for hostile networks.

Those limits are useful because they keep the claim small. `cisakev` watches CISA's exploitation signal, keeps a searchable local copy and moves new entries closer to the people who need to decide. The decision still needs the environment.
