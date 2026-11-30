# 2 — Root cause and cascade

Covers **Factor 1–4** and **How the disruption spread** (pp. 6–8).

## The four factors

The report does not describe four unrelated causes. It separates a latent implementation defect from the operating conditions that made it visible and the load redistribution that amplified it.

| Factor | What it contributes |
| --- | --- |
| 1. Connection-processing defect | Lock contention exhausted CPU and memory under certain load; a deployed update introduced the regression |
| 2. Reduced server capacity | Routine maintenance had about 14% of gateway capacity out of service |
| 3. Teams failover | Teams traffic moved onto the redundant gateway shared with Exchange Online |
| 4. Peak load | North American traffic reached its daily peak and demanded more from the remaining gateway fleet |

### Factor 1 — the defect

A latent defect in the gateway's Windows server implementation became an availability defect under contention:

> A latent defect caused Windows servers to become overwhelmed and unresponsive under certain load conditions. This was due to lock contention inside an internal Windows process which caused the machine's resources (CPU & memory) to be exhausted.
>
> — Factor 1: Connection-processing defect, p. 6

The change was introduced by an update and had been deployed for months:

> The change that introduced the defect started deployment in July of this year. The update went through safe deployment and saturated globally over several weeks, during which time no issues were observed.
>
> — Factor 1: Connection-processing defect, p. 6

**Timing boundary:** the incident occurred on November 12, so the report places the defective update's rollout before, not during, the incident. The report does not give the exact July date or when every server/capacity unit finished receiving it. “For more than three months” therefore establishes an approximately months-long latent period, but it does not by itself prove that every affected server received the change on the same date. Calling the bug “latent” means the change remained benign under earlier operating conditions; it does not mean Microsoft deployed or first enabled the update at the moment the incident began.

Newer SKUs mattered: they had more cores and could sustain more concurrent requests, which increased contention and made the defect more likely:

> This impacted our newer SKU hardware, but not the older generation SKUs in the service. The newer SKUs have more cores, which allows for more concurrent requests which led to higher contention which triggered this latent defect.
>
> — Factor 1: Connection-processing defect, p. 6

A test gap followed:

> Our normal load testing did not detect the issue because the traffic conditions were different from those observed during the incident and SKUs used in our labs reduced the likelihood of encountering this defect.
>
> — Factor 1: Connection-processing defect, p. 6

### Factor 2 — less initial headroom

The maintenance window removed almost 14% of gateway capacity:

> Nearly 14% of server capacity for the networking gateway was out of service as part of routine operations when we deploy the latest version of the service on these servers.
>
> — Factor 2: Reduced server capacity, p. 6

The report says this alone was not enough to cause impact. It matters because it reduced the margin available when another workload and the latent defect appeared at once.

### Factor 3 — a failover changed the workload

Teams uses a separate gateway normally, but rerouted onto the Exchange Online gateway after a US East routing issue:

> At 1:07 AM UTC on November 12, there was a shift of Teams traffic due to a routing issue on its networking gateway in the US East region which caused Teams connection timeouts and triggered an automatic failover to the redundant network gateway that also supports Exchange Online.
>
> — Factor 3: Teams failover, pp. 6–7

This shift alone did not break the service at 1:07 AM. The report says the gateway stayed healthy for roughly 16 hours, until peak traffic arrived.

### Factor 4 — peak load was the trigger window

Broad North American failures began near 4:00 PM UTC on November 12 as traffic approached its daily peak:

> The first failures in North America occurred near the start of the business day on the US East Coast. Broad failures in North America began at approximately 4:00 PM UTC on November 12, as US traffic approached its daily peak.
>
> — Factor 4: Peak Load Conditions, p. 7

The report's causal sentence joins these conditions:

> Taken together, the peak traffic, shift in Teams traffic and the reduced server capacity caused the network gateway to encounter the latent bug from July. This caused requests to build up until servers ultimately stopped responding.
>
> — Factor 4: Peak Load Conditions, p. 7

## How the disruption spread

The gateway is a fleet of “capacity units,” each containing compute and networking infrastructure:

> The network gateway is composed of thousands of ‘capacity units’ which represent shards of capacity, each shard is composed of compute servers and networking infrastructure.
>
> — How the disruption spread, p. 7

Normally, traffic managers redirect traffic away from an unhealthy unit. During this incident, that mechanism became part of a feedback loop:

1. A capacity unit became unhealthy.
2. Traffic moved to the remaining healthy units.
3. Those units absorbed the extra load and became more likely to trigger the defect.
4. The regional server pool shrank, raising pressure further.
5. Redirection then moved traffic to other regions, exposing their same-performance-regression risk.

At the lowest point:

> More than 80% of servers were unresponsive.
>
> — How the disruption spread, p. 8

Within about two hours of the first broad North American failures, every region had affected servers:

> Within about two hours of the broad failures that began in North America, servers in every region were affected globally.
>
> — How the disruption spread, p. 8

## Reading aid: an incident causal chain

This is a note's model, not an additional claim from the report:

```text
latent lock-contention defect
        +
maintenance capacity loss + Teams traffic failover + peak concurrency
        |
        v
CPU/memory exhaustion and request queue growth
        |
        v
servers become unresponsive
        |
        v
less healthy capacity remains
        |
        v
traffic redistribution concentrates load elsewhere
        |
        v
other units, then other regions, trigger the same defect
```

The distinction is worth preserving: the update is **the defect source**, the July-to-November operating history is **why it was latent**, and the four-factor coincidence is **why it was triggered**. Repeated failover and regional redirection are **the blast-radius mechanism**, not a fourth root cause.
