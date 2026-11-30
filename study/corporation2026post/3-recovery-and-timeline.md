# 3 — Recovery and timeline

Covers **Mitigation of incident**, **Why recovery took longer**, and **Actions Taken** (pp. 8–13).

## Why recovery was difficult

The immediate mitigation separated Teams, OneDrive, SharePoint, and Office traffic from the affected gateway so responders could focus on restoring health:

> The first step in recovery was to quickly move Teams, OneDrive, SharePoint, and Office apps traffic to the redundant network gateway alleviating load and reducing impact to those services.
>
> — Mitigation of incident, p. 8

Two operational problems made the repair slow.

**Servers became unhealthy again on return.** When recovered servers were put back into traffic, queued client connections overwhelmed them:

> Recovery took longer than usual because as gateway servers returned to service, they were immediately overwhelmed by queuing client traffic and became unresponsive again.
>
> — Why recovery took longer, p. 8

**The old change was no longer easy to roll back.** It had already deployed globally and the usual safe-change rollback signals did not immediately identify it:

> Because the defect came from a change deployed several months earlier, our change auditing and diagnostics processes took longer to identify the Windows change as the root cause.
>
> — Why recovery took longer, p. 8

The report identifies three long-recovery factors in its executive summary:

1. identifying the months-old root-cause change;
2. the restart-and-patch sequence on each server; and
3. repeating the repair across the worldwide fleet.

## The server recovery sequence

> Applying the fix on a gateway server required five steps: (1) the server had to be taken out of service so it would not take load when restarted, (2) the server had to be restarted from its failed, unresponsive state, (3) the patch was then applied, (4) the server was restarted a second time for the patch to be active, and (5) the server was put back into service.
>
> — Why recovery took longer, p. 8

The removal step is important. Restarting alone would not activate the patch; recovery requires a service lifecycle that takes the server out of traffic, applies and activates the fix, and then restores it in a controlled way.

At fleet scale, groups of capacity units were moved out of traffic rotation, repaired concurrently, and returned as a group:

> We moved large groups of ‘capacity units’ out of traffic rotation, recovered all the unresponsive servers in those capacity units concurrently, and then returned the group of ‘capacity units’ to service.
>
> — Why recovery took longer, pp. 8–9

## Key timeline

| UTC time | Event | Why it matters |
| --- | --- | --- |
| Nov 12, 12:25 AM | Teams users saw timeouts in the US East alternative gateway | The failover sequence began before Exchange reached broad impact |
| Nov 12, 1:07 AM | Automated failover moved Teams traffic onto the gateway shared with Exchange Online | Factor 3 entered the system; initial impact was not immediate |
| Nov 12, 4:03–4:17 PM | Anomaly detection saw rising connectivity problems and automation redirected traffic | Isolation and mitigation began as errors accumulated |
| Nov 12, 4:20 PM | On-call engineers received a high-priority Exchange alert | Customer and engineering response formally started |
| Nov 12, 4:25–5:03 PM | Multiple Exchange connection methods were confirmed affected | Root-cause investigation narrowed toward access gateways |
| Nov 12, 5:32 PM onward | Recovery automation redirected traffic, but degradation continued across regions | Redistribution alone did not stop the regression |
| Nov 12, 7:20 PM | Elevated load was traced to unexpectedly unavailable servers, not overall traffic growth | The responder model shifted from “too much demand” to “too little healthy capacity” |
| Nov 12, 9:00–11:55 PM | Alternative health checks and automated recovery were tried; recovered servers later failed again | A partial return to service was not a sustained recovery |
| Nov 13, 12:30–1:15 AM | Teams identified connection negotiation and reduced load pressure | The work focused on the exact overwhelmed process and admission pressure |
| Nov 13, 7:20 AM | A mitigation reverted the defective change for part of the fleet | The first validated corrective configuration entered production |
| Nov 13, 8:00 AM | The rollback was expanded to regions entering peak business hours | Rollout followed region and load rather than a blind global switch |
| Nov 13, 11:35 AM | Europe returned to healthy levels | Regional stability became sustained in one major region |
| Nov 13, 2:17 PM | Global Outlook on the web returned to expected levels | The user-facing major access scenario stabilized |
| Nov 13, 3:54 PM | Most major access methods reached normal traffic levels | Broad recovery was complete, with monitoring still ongoing |
| Nov 13, 4:10 PM | Active customer impact ended; mail-backlog recovery began | Active-impact and backlog-recovery phases were distinct |
| Nov 14, 4:15 AM | Final updates were issued and the incident was resolved | Sustained monitoring closed the incident |

The precise timeline entries start on p. 9 and continue through p. 13.

## Reading aid: response phases

A useful mental model has four overlapping phases:

1. **Detection and containment** — 12:25 AM–4:20 PM: traffic shifts, anomaly detection, alerting, and manual/automated redirection.
2. **Hypothesis and patch testing** — 4:20 PM–12:30 AM: access telemetry, health checks, server restarts, and investigation of processor and connection processes.
3. **Corrective fleet rollout** — 7:20 AM onward: revert the change in portions, then expand to healthy and peak regions.
4. **Stability and backlog** — 11:35 AM onward: regional recovery, webmail recovery, queued mail clearing, extended monitoring, final resolution.

The last column in the timeline is from the note's own synthesis. The timestamps and events are taken from the report's **Actions Taken** section, pp. 9–13.
