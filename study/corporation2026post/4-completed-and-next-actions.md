# 4 — Completed and planned actions

Covers **Completed actions** and **Next Steps** (pp. 13–15).

## Actions completed

The report distinguishes work that restored the immediate incident from work intended to prevent recurrence or reduce blast radius.

| Completed action | Immediate purpose |
| --- | --- |
| Developed and applied an update that reverted the connection-handling change | Removed the defective regression |
| Permanently updated the Windows image used by all server deployments | Ensure existing and future deployments receive the fix |
| Extended email delivery retry time from 24 to 48 hours | Avoid premature non-delivery reports and give recovery more time |
| Added additional gateway capacity | Improve headroom during and after recovery |
| Added monitoring for traffic-redirection patterns and connection-handler health | Surface unhealthy redirection and server conditions earlier |
| Implemented temporary guardrails against automatic traffic distribution | Prevent cascading traffic spread while responders investigate |
| Returned servers from maintenance | Restore the routine capacity lost during the incident |

> We permanently updated the Windows image to include the fix which will get applied on all new and existing server deployments.
>
> — Completed actions, p. 13

The report is careful to distinguish temporary and permanent measures. Temporary guardrails slowed or prevented cascading redistribution, but the next steps include redesigning the traffic-distribution and failover systems rather than relying on guards indefinitely.

## Follow-up themes

The **Next Steps** table organizes the follow-up by finding and target completion date.

| Theme | Planned action | Reported timing |
| --- | --- | --- |
| Blast radius | Fix traffic distribution so failures do not cascade across regions | CY26 Q4 |
| Failure zones | Design smaller regional failure zones | TBD |
| Workload isolation | Partition gateway capacity into pools for Teams, mail, and Outlook connectivity | CY27 Q1 |
| Failover design | Ensure a routing issue in one region does not move all Teams traffic worldwide | CY26 Q4 |
| Failover testing | Scope drills to cover peak conditions and safe-deployment changes together | TBD |
| Diagnosis | Improve Windows-change auditing and diagnostics collection | CY27 Q1 |
| Fleet recovery | Improve procedures for validating and distributing corrective configuration fleet-wide | CY27 Q1 |
| Server rejoining | Add gradual traffic ramp-up and admission control; throttle protocols, workloads, or regions | TBD |
| Retry behavior | Improve backoff and retry behavior across services | TBD |
| Load testing | Test newest high-core hardware with production-representative traffic at peak-load limits | CY27 Q1 |
| Capacity | Add more gateway headroom | CY27 Q1 |
| Capacity detection | Detect extended capacity loss before it removes enough headroom | CY26 Q4 |
| Communications | Improve detection and automate notification faster | CY26 Q4 |

The report summarizes the rationale directly:

> The actions described below consolidate engineering efforts to restore the environment, reduce issues in the future, and enhance resiliency of Microsoft 365 services.
>
> — Next Steps, p. 14

## What these actions reveal

### 1. Blast-radius controls are the main architectural response

A repair of the latent defect removes the software regression, but it does not on its own answer how much of the fleet can be affected if another defect appears. The planned work changes traffic distribution, failure-zone size, workload pools, and retry behavior.

### 2. Fleet re-entry is treated as a load-management problem

Returning unhealthy servers to service is not enough. The report proposes gradual ramp-up, admission control, protocol/workload/region throttles, and backoff behavior so recovery traffic does not immediately overwhelm repaired capacity.

### 3. Diagnostics are part of availability

Change auditing and diagnostics are in the action table because late root-cause identification extended recovery. The plan is to make the Windows change and its deployment state discoverable sooner.

### 4. Testing is meant to cross variables

The next step is not only “load test more.” It combines newest high-core hardware with representative production traffic and regular peak-limit runs. The report also calls for failover drills that include peak conditions and other rollout changes.

## Reading aid: immediate vs. preventive work

```text
Immediate containment
  revert change + fix Windows image + extra headroom + guardrails

Recovery learning
  server ramp-up + admission control + fleet rollback procedures + diagnostics

Blast-radius learning
  smaller failure zones + workload pools + regional failover + retry backoff

Validation learning
  peak load tests + scoped failover drills + capacity-loss detection

Communication learning
  earlier automated customer notification
```

The plan is a portfolio rather than a single patch: the immediate incident was corrected in the Windows deployment, while the longer-term work targets cascade boundaries, recovery admission, diagnosis, testing, and communications.
