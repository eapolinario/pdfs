# 1 — Executive summary and impact

Covers **Incident Information**, **Executive Summary**, **User Impact**, and **Scope of Impact** (pp. 2–5), plus the final resolution state on p. 13.

## Incident frame

The report identifies two incident IDs and the shared affected infrastructure:

> **EX1550543** – Users may have been unable to connect to their mailboxes in Exchange Online through multiple connection methods. Users were unable to send or receive email. **MO1550821** – Users may be unable to access or perform several actions in Microsoft 365 services.
>
> — Incident Information, p. 2

The main scope is Exchange Online, but the outage crosses many services that depend on Exchange data or connectivity:

- Microsoft 365 Copilot
- Microsoft Teams
- SharePoint Online and OneDrive for Business
- Microsoft Defender and Purview
- Microsoft Fabric, Intune, Planner, Power Apps, Power BI, and Universal Print

The report stresses that this was a gateway failure, not a data compromise:

> This incident was confirmed not to be caused by a cyberattack, and we found no evidence of malicious activity. This change was not caused by AI tooling.
>
> — Executive Summary, p. 2

The two important data outcomes are also explicit:

> No mail was lost, and all queued messages were successfully delivered. The incident did not impact customer data at rest.
>
> — Executive Summary, p. 2

These two statements describe different concepts: queued mail recovery and customer data at rest. They do not say that every delayed message remained untouched — the report later says some delayed messages for inactive consumer mailboxes expired and their senders received non-delivery reports.

## The primary impact

The primary scenario was broad Exchange Online accessibility loss:

> The most significant impact affected Exchange Online, with most users being unable to access their mailbox through Outlook or other mail clients. Additionally, email delivery was delayed for most users.
>
> — Executive Summary, p. 2

The detailed impact included several degradations that are worth keeping separate:

| Area | Failure mode |
| --- | --- |
| Mailbox access | Outlook, Outlook on the web, mobile, Exchange ActiveSync, and REST APIs were unavailable or substantially degraded |
| Mail delivery | Sending and receiving degraded; queued enterprise messages were retried and delivered |
| Mail search | Search degraded because Exchange Online was unavailable or slow |
| Integrations | Business applications and APIs that rely on Exchange connectivity failed |
| Teams | Calendar, presence, search, channels, and room or desktop phone state were affected |
| Purview / Defender | Portals, policy processing, audit, alerts, protected-content operations, and threat protection could be delayed |
| SharePoint / OneDrive | Early failures or slowness spread through features that depend on Exchange data |

The Exchange section distinguishes enterprise and consumer mail carefully:

> All queued enterprise messages have since been delivered, and we have found no enterprise messages that were permanently lost.
>
> — **Exchange Online** impact detail, p. 3

It also documents an edge case:

> Some delayed messages destined for consumer mailboxes that had been inactive for more than 30 days expired, and senders received non-delivery reports.
>
> — **Exchange Online** impact detail, p. 3

That is a useful reminder that “no lost mail” can coexist with nonzero user-visible message expiration; the report's scope should not be reduced to a single boolean.

## Scope and resolution

The report says impact severity varied by region and access method:

> This event affected most users when they accessed or used features that rely on Exchange Online. The severity of impact varied by region, connection method, and time over the course of the incident.
>
> — Scope of Impact, p. 5

The incident window has both an active-impact end state and a later resolved state:

- Broad failures began in North America around 4:00 PM UTC on November 12.
- On November 13 at 4:10 PM UTC, active impact was declared over and mail-backlog recovery began.
- On November 14 at 4:15 AM UTC, the incident was declared resolved after extended monitoring confirmed stability.

> After extended monitoring confirmed service stability, the incident was declared resolved.
>
> — Actions Taken / resolution entry, p. 13

## Reading aid: what to hold onto

**User impact is a graph, not one outage.** Exchange Online is the central failure, while Teams, Purview, Copilot, SharePoint, Defender, and Print are affected according to whether they depend on the gateway or Exchange data. This matters for interpreting the report: some services remained mostly online, but dependent features could still fail.

**The final outcome has stages.** Recovery is not one timestamp. It includes regional recovery, expected webmail availability, backlog clearing, sustained monitoring, and a separate declaration of resolution. A guide that only records 4:10 PM UTC would miss the final stability and mail-recovery stages.
