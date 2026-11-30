# Post Incident Report for Microsoft 365

Microsoft Corporation, 2026 · 15 pp.

- PDF: [`files/corporation2026post.pdf`](../../files/corporation2026post.pdf)
- Source: <https://tianyin.github.io/misc/pir_microsoft_365_11-12-2026.pdf>
- Report date: November 20, 2026
- Incident: November 12–14, 2026
- Incident IDs: `EX1550543` / `MO1550821`

A latent Windows connection-processing defect remained silent for months. It became disruptive only when it coincided with reduced gateway capacity, a Teams failover, and peak North American traffic. The resulting server unresponsiveness then propagated through load redistribution and traffic failover across regions. The report's useful center is not only the root cause, but the separation between the **latent defect**, the **conditions that exposed it**, and the **redistribution mechanisms that widened its blast radius**.

## Notes

| Note | Covers |
| --- | --- |
| [1. Executive summary](1-executive-summary.md) | Scope, user impact, confirmed outcomes, and the report's framing |
| [2. Root cause and cascade](2-root-cause-and-cascade.md) | The four causal factors, trigger conditions, and regional propagation |
| [3. Recovery and timeline](3-recovery-and-timeline.md) | Why recovery took longer, the five-step server fix, and key UTC events |
| [4. Completed and next actions](4-completed-and-next-actions.md) | Immediate mitigations and the report's blast-radius, recovery, testing, and capacity plans |
| [5. Microsoft engineering evidence](5-engineering-architecture.md) | Named Exchange engineers' talks and the 2023 NetPanel NSDI paper; what they establish and what they leave unknown |

## Recommended reading path

1. Read the executive summary and end state in [1. Executive summary](1-executive-summary.md).
2. Build the causal model in [2. Root cause and cascade](2-root-cause-and-cascade.md): defect → trigger conditions → overload → redistribution → global spread.
3. Follow the responder's clock in [3. Recovery and timeline](3-recovery-and-timeline.md).
4. Separate work already completed from proposed follow-up in [4. Completed and next actions](4-completed-and-next-actions.md).
5. Read [5. Microsoft engineering evidence](5-engineering-architecture.md) to separate the 2026 report from older architecture descriptions.

## The shape of the incident

A useful timeline boundary is:

| Stage | Timing in the report |
| --- | --- |
| Defective change introduced | Deployment began in July 2026 |
| Global saturation | Over several weeks after rollout began |
| Incident trigger | November 12, 2026 |
| Resolution | November 14, 2026 |

1. **A change created latent risk.** The report says a connection-handling change began deployment in July 2026 and reached global saturation over several weeks. It then remained apparently harmless for more than three months. This was a pre-November deployment, not a change first rolled out during the November 12 incident; the report gives neither an exact July date nor a server-level saturation timestamp.
2. **Ordinary conditions exposed it.** Nearly 14% of gateway capacity was under maintenance, Teams traffic moved onto Exchange Online gateways, and North American traffic approached its peak.
3. **Redistribution amplified the failure.** Traffic moved to fewer healthy capacity units, then to other regions. The lowest North American fleet utilization was more than 80% unresponsive.
4. **Recovery required both diagnosis and fleet operations.** Microsoft had to identify the change, take servers out of load, restart and patch them, restart them again, and return groups of capacity units to service in controlled stages.

## Open questions

- [ ] Did safe deployment exercise the combination of newer high-core SKUs, maintenance-related capacity loss, a Teams failover, and peak traffic — or only each condition separately?
- [ ] Does the November 2026 gateway architecture still use the DAG and front-end capacity-unit boundaries described in the 2014 engineering talk, or have those boundaries changed?
- [ ] The report gives only “July” and a several-weeks saturation period. Was the defective update fully present on every affected capacity unit before November 12, and if not, what residual deployment state existed at the start of the incident?
- [ ] What was the false-negative boundary in the existing load tests: traffic mix, hardware mix, concurrency, or test duration?
- [ ] Why did change auditing take long enough that safeguards for recent deployments could not identify the July change promptly?
- [ ] How will smaller failure zones and workload-pool partitioning prevent a healthy region or workload pool from inheriting a failed one?
- [ ] What is the concrete admission-control design for servers rejoining the fleet, and how are queued reconnects and retries paced rather than admitted all at once?
- [ ] How will failover drills test peak conditions and simultaneous configuration changes, rather than each failover in isolation?
- [ ] The report says no enterprise mail was permanently lost, although some delayed messages to inactive consumer mailboxes expired. Is that distinction sufficient for an end-user impact assessment?
- [ ] Which signals can reduce first customer notification from roughly 20 minutes after broad impact, and how much earlier will those signals trigger communication?
