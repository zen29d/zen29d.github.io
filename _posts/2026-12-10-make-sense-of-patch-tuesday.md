---
title: "How to Make Sense of Patch Tuesday"
description: "December 2025 had 59 Microsoft CVEs to act on. December 2026 has 1,324. A ranking, a decision tree and a watch list for the few that matter."
date: 2026-12-10 00:40:00 +0530
categories: [Security]
tags: [patch-tuesday, vulnerability-management, ssvc, cisa-kev, epss, windows]
mermaid: true
image:
  path: /assets/images/make-sense-of-patch-tuesday/cover.svg
  alt: "One dot per Microsoft CVE to act on: 59 in December 2025, 1,324 in December 2026, with the 36 picked on day 0 highlighted"
---

December 2025's Patch Tuesday had **59** Microsoft CVEs that needed customer action. December 2026's has **1,324**, and the full update guide lists **2,337** once Azure Linux, Edge and third-party components are counted.

Nobody patches 1,324 things on a Tuesday, and nobody needs to: only a few percent are ever exploited. The work is finding those early. We can do it in three passes, using a small script that runs against any month: rank the month on Microsoft's own data, decide the short list with a tree that knows the current estate, and watch the near misses.

## 01: THE NOISE

**Most of the list is not your list**

The update guide now carries CVEs from other CNAs for components Microsoft ships, so the total is inflated by design.

| Filter (December 2026) | CVEs left |
| --- | ---: |
| Everything in the December update guide | 2,337 |
| Assigned by Microsoft (1,327 on Dec 8, 2 earlier in the month) | 1,329 |
| Customer action required (not fixed server-side in the cloud) | 1,324 |
| Rated **Critical** | 102 |
| Microsoft says **Exploitation More Likely** or **Detected** | 42 |
| **Exploited** or **Publicly Disclosed** | 4 |

Where the other ~1,000 went:

- `[AZURE LINUX]` 806 Mariner CVEs: open-source fixes assigned by other CNAs (602 by the Linux kernel CNA). Noise unless you run Azure Linux.
- `[CHROMIUM]` 202 Edge CVEs assigned by Chrome. Edge updates itself: a browser-version check, not a Patch Tuesday job.
- `[CLOUD]` 5 CVEs Microsoft fixed in the service itself (*Customer Action Required: No*).

And of the 102 Criticals, **38 are Hyper-V**. Critical is a severity label, not a to-do list.

## 02: THE GROWTH

**From about 100 a month to about 1,300 a month in half a year**

All counts here come from Microsoft's monthly [CVRF documents](https://api.msrc.microsoft.com/cvrf/v3.0/updates): CVEs Microsoft assigned itself that need customer action, without Azure Linux, Chromium and cloud-only fixes. From 2017 to 2025 the yearly total stayed between about 700 and 1,300 (1,175 in 2025). 2026 stands at 6,668, almost all of it in the second half:

```mermaid
xychart-beta
    title "Per month, 2025 vs 2026"
    x-axis [Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Oct, Nov, Dec]
    y-axis "CVEs" 0 --> 1500
    line [161, 64, 60, 126, 74, 69, 132, 108, 89, 169, 64, 59]
    line [115, 57, 81, 166, 136, 203, 641, 417, 971, 1461, 1096, 1324]
```

June 2026 (203) was already called a record ([Dark Reading](https://www.darkreading.com/vulnerabilities-threats/blame-ai-patch-tuesday-record-206-cves)). July tripled it, and October went past 1,400 ([Threat Landscape](https://threatlandscape.io/blog/microsoft-october-2026-patch-tuesday-1413-cves-windows-shell-zero-day)). Most write-ups point, at least in part, to **AI-assisted vulnerability discovery** ([Security Boulevard](https://securityboulevard.com/2026/10/ai-fuels-record-microsoft-patch-tuesday-report/)); December's NemesIIS bug in .NET Framework was found with a mix of manual analysis and AI models ([CSA](https://labs.cloudsecurityalliance.org/research/csa-research-note-nemesiis-iis2bleed-aspnet-rce-20261209-csa/)). News sites count slightly differently, so their totals are a few percent off from mine; the trend is the same.

## 03: WHY RANKING IS NO LONGER OPTIONAL

**The monthly count grew more than tenfold in a year. The number of attackers did not.**

I backtested January 2024 to September 2026: 33 months, 5,035 Microsoft CVEs needing action, 116 of them ended up exploited (CISA KEV and similar lists):

- `[FLAGGED]` 69 were exploited when the patch shipped. Microsoft's *Exploited* flag marks every one: easy.
- `[LATER]` 47 were exploited **after** the patch, about 1.4 a month. These are what a ranking has to find, and nothing on the list makes them stand out.

Against that volume:

- `[THE OLD RULE]` "Patch every Critical first" meant about 7 CVEs a month in 2025 and means 102 in December 2026. Over the backtest it covered only 12 of the 87 CVEs that reached CISA KEV.
- `[MICROSOFT'S OWN LIST]` *More Likely* or *Publicly Disclosed* gave about 15 CVEs a month and caught about half of the later-exploited ones (11 of 21 in KEV). In December 2026 that list alone is 42.
- `[THE CLOCK]` Exploits arrive faster. iis2bleed (section 08) had a third-party PoC on GitHub the same day. NemesIIS had a public PoC on patch day, exploitation attempts within about a day ([CSA](https://labs.cloudsecurityalliance.org/research/csa-research-note-nemesiis-iis2bleed-aspnet-rce-20261209-csa/)), and a KEV entry on Dec 9.

Disclosures grew much faster than exploitation. A team can only look closely at so many CVEs a month, so those few have to be picked on evidence.

## 04: WHAT MICROSOFT ALREADY TELLS YOU

**Five fields that carry most of the signal**

Every CVE page has fields that do more work than the CVSS number everyone quotes:

- `[EXPLOITED]` Seen in the wild. December: 2.
- `[PUBLICLY DISCLOSED]` Details were public before the fix. Not exploited, but the clock started early. December: 2.
- `[EXPLOITABILITY INDEX]` *Exploitation Detected/More Likely/Less Likely/Unlikely*: Microsoft's forecast. December: 1 Detected, 41 More Likely, 1,178 Less Likely, 103 Unlikely.
- `[CVSS VECTOR]` Read the vector, not the score. `AV:N/PR:N/UI:N` is "network, no login, no click": **47** December RCEs have exactly that shape.
- `[TEMPORAL E:]` Exploit-code maturity: `E:U` unproven, `E:P` proof of concept, `E:F` functional. December: 2 `E:F` (the exploited ones), 4 `E:P`, the other ~1,300 `E:U`.

> The exploited ones did not arrive on Tuesday. Azure API Management ([CVE-2026-139934](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-139934)) was published on **Dec 3** and Exchange OWA ([CVE-2026-145693](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-145693)) on **Dec 6**; both were in the [KEV catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) a day later. Patch Tuesday starts before Tuesday.
{: .prompt-info }

These fields answer "how worried is Microsoft?", not "how worried should *I* be?". The second question is section 06.

## 05: A RANKING WITH A BUDGET

**Five tiers, one score, a cap per component**

The ranking runs on release day, on Microsoft's data plus known-exploited lists, so it works before any other feed has caught up.

| Tier | Rule | December 2026 |
| --- | --- | ---: |
| **must** | Microsoft says exploited at release, or publicly disclosed | 4 |
| **headline** | Unauthenticated network RCE in a network-facing service, whatever its score | 7 |
| **top** | The best 25 by score, at most 3 per component (headline CVEs count toward the 3) | 25 |
| **watch** | The next 50 by score | 50 |
| **rest** | Everything else | 1,238 |

### The score

A sum of hand-picked weights:

| Signal | Weight | Why |
| --- | ---: | --- |
| Microsoft: *Exploitation More Likely* (or *Detected*) | 3 | The best day-0 signal Microsoft gives. |
| Component history | 0 – 3 | Half a point per earlier CVE in the same component on a known-exploited list, capped at 3. Some components get exploited month after month. |
| Network-facing server component **and** `AV:N` | 2 | Exchange, SharePoint, IIS/http.sys, RDP, DNS Server, SMB, Kerberos, Netlogon, NTLM, QUIC, OpenSSH and friends: where mass exploitation happens. |
| `AV:N` | 1 | Reachable over the network. |
| `PR:N` | 1 | No account needed. |
| `UI:N` | 0.5 | No click needed. Half weight: plenty of exploited bugs need one. |
| Impact | 0.5 – 1 | RCE 1, elevation of privilege and security feature bypass 0.6, spoofing 0.5. Info disclosure and DoS get nothing. |

The weights are picked by hand, not fitted: with 47 positives in under three years, a fitted model would mostly learn noise. Three details matter more than the weights:

- `[THE CAP]` One month can carry 40 SharePoint CVEs, all inheriting SharePoint's exploit history; without a cap, 14 of December's top 25 were SharePoint. CVEs in one component usually share one fix, so three are enough to get it patched.
- `[THE BUDGET]` 25 is a choice. In the backtest the top 25 caught 30 of the 47 later-exploited CVEs (37 counting "same component, same month"), the top 40 caught 38. Pick what your team can actually look at.
- `[THE HEADLINE TIER]` The score predicts *exploitation*, but some CVEs matter because everyone asks about them on Wednesday. December's MsQuic bug ([CVE-2026-135352](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-135352)) is Critical, 9.8, one packet, no login, no click, yet rated *Less Likely* with no exploit history, so it scores around #70. The headline tier takes every such "9.8 shape" in a network-facing service so the loud ones are covered. In the backtest it caught no extra exploited CVEs and cost less than one CVE a month: it exists so they are never *missed*, not because they are likely. File-format bugs (Visio, codecs) scored `AV:N/UI:N` don't count: nobody sends those to a server in one packet.

### Where is CVSS?

Only the vector is in the score; the number just breaks ties. CVSS answers *"how bad if exploited?"*, triage needs *"will it be exploited, and can they reach it here?"* The 87 CVEs that reached CISA KEV in the backtest, by base score:

| CVSS base score | CVEs | Ended up in KEV | Rate | Share of all exploited |
| --- | ---: | ---: | ---: | ---: |
| 9.0 and above | 134 | 10 | 7.5% | 11% |
| 8.0 – 8.9 | 1,040 | 15 | 1.4% | 17% |
| 7.0 – 7.9 | 2,520 | 48 | 1.9% | **55%** |
| below 7.0 | 1,341 | 14 | 1.0% | 16% |

A 9.0+ bug is about four times as likely to be exploited as average, so high scores are not noise. But nine in ten exploited bugs scored **below** 9.0, and more than half sat at 7.x. The most common exploited class is elevation of privilege (40 of 87): the local kernel or driver EoP that ransomware crews chain after a phish. Those score 7.0 to 7.8 by design and are rated *Important*. December looks the same: of the 42 *More Likely*/*Detected* CVEs, 28 score 7.x and 23 are EoP, while 73 of the 102 Criticals end up in *rest*.

Adding CVSS as a weight didn't help (later-exploited CVEs caught in the top 25, without the two already in *must*):

| Variant (with component history, top 25) | Caught |
| --- | ---: |
| The score above | 15 of 19 |
| The score plus a CVSS term (every weight I tried) | 15 of 19 |
| CVSS base score alone | 11 of 19 |

It pushes down exactly the mid-range bugs attackers like (an NTLM hash leak at 6.5, kernel EoPs at 7.8). Read CVSS, but don't sort by it.

### The script

[`pt_rank.py`](/assets/other/pt_rank.py) implements the above: Python standard library only, one month at a time, from Microsoft's public CVRF API. The heart of it:

```python
IMPACT = {"Remote Code Execution": 1.0, "Elevation of Privilege": 0.6,
          "Security Feature Bypass": 0.6, "Spoofing": 0.5}

def score(r):
    v = r["vector"]
    return (3.0 * (r["rating"] in ("Exploitation More Likely", "Exploitation Detected"))
            + 2.0 * bool(EDGE.search(r["tag"]) and "AV:N" in v)
            + 1.0 * ("AV:N" in v) + 1.0 * ("PR:N" in v) + 0.5 * ("UI:N" in v)
            + IMPACT.get(r["impact"], 0.0))
```

```console
$ python pt_rank.py 2026-Dec
2026-Dec: 1324 Microsoft CVEs needing action  {'must': 4, 'headline': 7, 'top': 25, 'watch': 50, 'rest': 1238}
must     exploited CVE-2026-145693   9.3  Microsoft Exchange Server     Microsoft Exchange Server Spoofing Vulnerability
must     exploited CVE-2026-139934   9.8  Azure API Management          Azure API Management Elevation of Privilege Vulnerability
must     disclosed CVE-2026-20961    7.2  Microsoft Entra Connect Sync  Microsoft Entra Connect Elevation of Privilege Vulnerability
must     disclosed CVE-2026-135312   6.8  Windows Narrator              Windows Narrator Elevation of Privilege Vulnerability
headline 8.5       CVE-2026-130196   9.8  Microsoft Office SharePoint   Microsoft Office SharePoint Remote Code Execution Vulnerabil
headline 8.5       CVE-2026-136562   9.8  Microsoft Office SharePoint   Microsoft Office SharePoint Remote Code Execution Vulnerabil
headline 5.5       CVE-2026-118158   9.8  Microsoft Exchange Server     Microsoft Exchange Server Remote Code Execution Vulnerabilit
...
```

`--top`, `--cap` and `--watch` change the budget; `--csv` writes every row. Edit the `EDGE` pattern to match what faces the internet in your estate. Left out on purpose: the component-history row (it needs a per-component KEV history, a data job), re-reading the month as Microsoft revises it, and acting on the watch tier (section 09).

## 06: FROM SCORE TO DECISION

**The score is the same for everyone. The decision depends on what you run.**

The score cannot know whether your Exchange faces the internet or whether you run Entra Connect at all. That step is a per-CVE decision against your own estate, and CISA's [SSVC guide](https://www.cisa.gov/sites/default/files/publications/cisa-ssvc-guide%20508c.pdf) is a good model: four questions, no points, four outcomes. **Track**: standard update timelines. **Track\***: the same, but monitor closely. **Attend**: sooner than standard, supervisors involved. **Act**: as soon as possible, leadership involved.

Three questions come from Patch Tuesday data; the fourth, *mission & well-being*, is what makes it your decision:

| SSVC decision point | Values | Where it comes from |
| --- | --- | --- |
| Exploitation | none/PoC/active | *Exploited* flag, CISA KEV → **active**. *Publicly Disclosed*, a public PoC or a detailed write-up → **PoC**. |
| Automatable | no/yes | `AV:N/PR:N/UI:N` is usually **yes**; a click, a login or physical access is usually **no**. |
| Technical impact | partial/total | RCE or SYSTEM/admin → **total**. DoS, a limited leak, one user's session → **partial**. |
| Mission & well-being | low/medium/high | Your inventory: internet-facing, identity, mail → **high**; a few internal hosts → **medium**; not deployed → drop it. |

SSVC has no "unknown": pick the most reasonable assumption and timestamp it.

<figure class="pt-flow" markdown="0">
<svg viewBox="0 0 730 225" role="img" aria-labelledby="ptflow-t" xmlns="http://www.w3.org/2000/svg">
<title id="ptflow-t">The month is ranked into three lanes. Must, headline and top: if the product is in my estate, SSVC decides Act, Attend, Track* or Track. Watch: a 90-day watch list, sent to SSVC on a new signal. Rest: the standard update cycle, sent to SSVC on a public PoC or KEV entry.</title>
<defs><marker id="ptflow-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="hd"/></marker></defs>
<rect x="1" y="8" width="104" height="210" rx="8"/>
<text x="53" y="104" class="b">Month's</text><text x="53" y="122" class="b">release,</text><text x="53" y="140" class="b">ranked</text>
<path d="M105,40 H223" marker-end="url(#ptflow-a)"/><text x="164" y="32" class="s">must, headline, top</text>
<path d="M105,118 H223" marker-end="url(#ptflow-a)"/><text x="164" y="110" class="s">watch</text>
<path d="M105,196 H223" marker-end="url(#ptflow-a)"/><text x="164" y="188" class="s">rest</text>
<rect x="225" y="18" width="120" height="44" rx="8"/><text x="285" y="45">In my estate?</text>
<text x="285" y="80" class="s">no → drop it</text>
<rect x="225" y="96" width="120" height="44" rx="8"/><text x="285" y="114">Watch list</text><text x="285" y="131" class="s">90 days</text>
<rect x="225" y="174" width="120" height="44" rx="8"/><text x="285" y="192">Standard</text><text x="285" y="209" class="s">update cycle</text>
<path d="M345,40 H403" marker-end="url(#ptflow-a)"/><text x="374" y="32" class="s">yes</text>
<g class="acc"><rect x="405" y="18" width="135" height="44" rx="8"/><text x="472" y="37" class="b">SSVC</text><text x="472" y="54" class="s">4 questions</text></g>
<path d="M540,40 H583" marker-end="url(#ptflow-a)"/>
<g class="acc"><rect x="585" y="18" width="140" height="44" rx="8"/><text x="655" y="37" class="b">Act · Attend</text><text x="655" y="54" class="s">Track* · Track</text></g>
<text x="655" y="80" class="s">Track* → watch list</text>
<path d="M345,118 H470 V64" class="d" marker-end="url(#ptflow-a)"/><text x="405" y="110" class="s">signal</text>
<path d="M345,196 H500 V64" class="d" marker-end="url(#ptflow-a)"/><text x="420" y="188" class="s">PoC or KEV</text>
<text x="585" y="122" class="s l">signal: KEV entry,</text><text x="585" y="138" class="s l">public PoC, write-up,</text><text x="585" y="154" class="s l">MSRC revision</text>
</svg>
</figure>

The lookup, condensed from Table 9 of the guide. Where impact changes the outcome, the cell reads *partial, total*:

| Exploitation · Automatable | Low | Medium | High |
| --- | --- | --- | --- |
| none · no | Track | Track | Track, Track\* |
| none · yes | Track | Track | Attend |
| PoC · no | Track | Track, Track\* | Track\*, Attend |
| PoC · yes | Track | Track, Track\* | Attend |
| active · no | Track | Track, Attend | Attend, Act |
| active · yes | Attend | Attend, Act | Act |

**Act** always needs active exploitation, and the column that changes the most outcomes is mission & well-being, the one only you can fill in.

## 07: DECEMBER THROUGH THE TREE

**Six CVEs, three different outcomes**

The four *must* CVEs, plus one *headline* and one *top*, for a typical enterprise: Exchange on-prem, IIS facing the internet, Entra Connect syncing identities, Windows 11 laptops.

| CVE | What | Rank | Exploit. | Auto. | Impact | Mission | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [CVE-2026-145693](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-145693) | Exchange OWA spoofing (XSS), CVSS 9.3 | must | active | no | partial | high | **Attend** |
| [CVE-2026-20961](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-20961) | Entra Connect EoP, CVSS 7.2 | must | PoC | no | total | high | **Attend** |
| [CVE-2026-135312](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-135312) | Windows Narrator EoP, CVSS 6.8 | must | PoC | no | total | medium | **Track\*** |
| [CVE-2026-139934](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-139934) | Azure API Management EoP, CVSS 9.8 | must | active | yes | total | depends | **Act** if you run a Classic tier |
| [CVE-2026-142748](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-142748) | .NET Framework RCE ("NemesIIS"), CVSS 9.8 | top | none → active | yes | total | high | **Attend** → **Act** |
| [CVE-2026-118158](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-118158) | Exchange Server RCE, CVSS 9.8 | headline | none | yes | total | high | **Attend** |

- `[EXCHANGE OWA]` Exploited and in KEV, yet **Attend**: the victim has to open a crafted mail (`UI:R`, not automatable) and the attacker gets a mailbox session, not the server (partial). Fast, not a fire drill; the Exchange Emergency Mitigation service can be verified the same day. With internet-facing OWA, rounding up is reasonable.
- `[ENTRA CONNECT]` Needs high privileges (`PR:H`), rated *Less Likely*; the CVE page says "later". The tree says **Attend**, because the prize is a privileged cloud account. Without the mission column this one is ranked too low.
- `[NARRATOR]` A lock-screen bypass needing someone at the keyboard (`AV:P`): total impact, not automatable, **Track\***. For kiosks and unattended lobby laptops it becomes **Attend**: same CVE, different estate, different answer.
- `[AZURE APIM]` Not fully fixed server-side: Classic-tier customers must act on a Service Health notice from November. If that is not you, drop it.
- `[NEMESIIS]` On Tuesday none · yes · total · high: **Attend**. A public PoC the same day, honeypot hits within a day, KEV on Dec 9: active, **Act**. Same CVE, one day later, a different answer.

What decided nothing: the CVSS score. The three 9.8s ended up on Act twice and Attend once; the 7.2 got the same Attend as the 9.3.

## 08: THE ONE THAT CHANGED OVERNIGHT

**HTTP.sys, Tuesday vs Wednesday**

[CVE-2026-145705](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-145705) shipped as a 7.5 *Important* information disclosure in HTTP.sys: not exploited, not disclosed, *Less Likely*. On Tuesday's facts the ranking was right: an edge component, no login, no click, but only a leak. The script puts it at **#55 of 1,324**, in *watch* (about #180 with component history), nowhere near the top 25.

Then the researchers published it as **iis2bleed** ([Security Affairs](https://securityaffairs.com/205069/hacking/iis2bleed-how-an-http-2-crash-in-windows-became-remote-code-execution-on-iis.html), [CSA](https://labs.cloudsecurityalliance.org/research/csa-research-note-nemesiis-iis2bleed-aspnet-rce-20261209-csa/), [Stingrai](https://www.stingrai.io/blog/iis2bleed-cve-2026-145705-http-sys-check-fix)):

- `[MECHANISM]` An HTTP/2 or HTTP/3 request with two byte ranges, one unsatisfiable, makes http.sys read past a cached file. HTTP/1.1 is not affected.
- `[WHAT LEAKS]` Neighbouring IIS worker memory, which can include `web.config` and its `machineKey`.
- `[THE CHAIN]` A leaked `machineKey` lets an attacker forge ViewState, which is code execution in the app pool. In the lab: the key in 36 requests, code execution in 39.
- `[CONDITIONS]` HTTP/2 or HTTP/3 on (HTTP/2 is the default for HTTPS on IIS 10), 8.3 short names on, `runAllManagedModulesForAllRequests` not true, and an explicit `machineKey` in `web.config`. Only the last is not a default.

Same CVE, new facts: technical impact goes to **total** for any site that keeps its key in `web.config`, and exploitation to **PoC** (a detailed write-up counts in SSVC, and a third-party PoC appeared on GitHub). On an internet-facing server: **Attend**, and the most urgent one on the list, because the fix alone is not the fix:

> Patching stops the leak. It does not un-leak a key. If the server was exposed, patch, **then rotate the `machineKey`** and any secrets that lived in that `web.config`.
{: .prompt-warning }

What did not move: Microsoft's 7.5, and EPSS (1.3% on Dec 9, with almost nothing to go on for a day-old CVE). Searching the CVE id on day one also missed much of the chatter, because people wrote "iis2bleed". What moved it was the watch: a public PoC repository and a [Hacker News thread](https://news.ycombinator.com/item?id=50814259) within hours. With component history it would have sat in *rest*, so run the PoC and KEV checks against the whole month, not just the watch tier.

## 09: THE WATCH LIST

**Re-run the tree when a signal changes**

The watch list is the *watch* tier plus anything SSVC put on **Track\***. For 90 days, any of these sends a CVE back to the tree (the first two are cheap enough to run against the whole month):

- `[KEV]` A CISA KEV addition flips exploitation to *active*. The [JSON feed](https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json) is small enough to diff every few hours.
- `[POC]` A public PoC on GitHub, Exploit-DB or Metasploit flips none → PoC. In the backtest, promoting on the first GitHub PoC within 90 days added about two CVEs a month and caught 7 later-exploited CVEs before exploitation. CVE-2024-21413 (Outlook "MonikerLink") had a PoC two days after the patch and reached KEV almost a year later.
- `[WRITE-UP]` A researcher blog can change *technical impact*, as iis2bleed did. Search by product and bug class too: bugs get nicknames.
- `[MSRC REVISION]` Exploited flags, new FAQs, changed Exploitability Index: the revision history is on every CVE page.
- `[EPSS]` A jump in [FIRST's EPSS](https://www.first.org/epss/) a week or two in is a decent tripwire; on day one it mostly reflects the CVE's shape.

Some CVEs will be missed whatever the method: *Less Likely*, no component history, no public PoC (the backtest's misses were BitLocker, Telephony, SQL Server). The watch list keeps those misses short.

## CLOSING

The update guide is not going back to 100 a month. AI-assisted discovery finds bugs faster than any team reads advisories. Keeping up means three passes, not reading faster:

1. **Rank** the month on Microsoft's own data, with a budget and a cap.
2. **Decide** the short list with a tree that knows your estate.
3. **Watch** the near misses, and re-run the tree when a signal appears.

> Patch Tuesday is not a list to finish. It is a list to sort, once on Tuesday, and again every time the world learns something new about it.

<style>
.pt-flow{ --pf-ink:var(--text-color,#34343c); --pf-mute:#8a9096; --pf-acc:#0E7C86; margin:1.5rem 0; }
@media (prefers-color-scheme: dark){ .pt-flow{ --pf-acc:#2DD4C6; } }
html[data-mode="dark"] .pt-flow{ --pf-acc:#2DD4C6; }
html[data-mode="light"] .pt-flow{ --pf-acc:#0E7C86; }
.pt-flow svg{ width:100%; max-width:730px; height:auto; display:block; margin:0 auto; font-size:14px; }
.pt-flow rect{ fill:none; stroke:var(--pf-mute); stroke-width:1.2; }
.pt-flow path{ fill:none; stroke:var(--pf-mute); stroke-width:1.2; }
.pt-flow path.d{ stroke-dasharray:4 3; }
.pt-flow .hd{ fill:var(--pf-mute); stroke:none; }
.pt-flow text{ fill:var(--pf-ink); text-anchor:middle; }
.pt-flow text.s{ fill:var(--pf-mute); font-size:12.5px; }
.pt-flow text.b{ font-weight:600; }
.pt-flow text.l{ text-anchor:start; }
.pt-flow .acc rect{ stroke:var(--pf-acc); stroke-width:1.6; }
.pt-flow .acc text.b{ fill:var(--pf-acc); }
</style>
