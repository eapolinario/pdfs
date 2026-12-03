# 5 — What Microsoft engineers have said about Exchange Online

Covers named Microsoft engineering talks and a 2023 USENIX paper. These sources complement the post-incident report, but none is a complete description of the November 2026 gateway defect or topology.

## Scale and routing

In **“Inside Exchange Online”** (Jeff Mealiffe, Microsoft Tech Summit, 2018), Mealiffe describes Exchange Online and Outlook.com sharing infrastructure:

- more than 150,000 physical servers;
- 35 datacenters across 16 countries;
- more than 70 network points of presence;
- service **front doors** that accept client requests and proxy them toward the appropriate location;
- geographically separate regions and sovereign Office 365 instances for data-sovereignty requirements.

In the talk, the front-door and routing layer minimizes the latency of client connections, while the backend stores and processes mailbox data. This establishes that Exchange Online has historically used an explicit global ingress/routing layer rather than a single monolithic datacenter.

> We have a number of go-local regions ... and service front doors, which are those network point of presence locations where we have some infrastructure that we'll take client requests and proxy them to the appropriate location.
>
> — Jeff Mealiffe, *Inside Exchange Online*, at roughly 3:08, Microsoft Tech Summit 2018

**“An Insider’s View of Exchange Online Connectivity”** (Jeff Mealiffe, MSExchangeTeam, 2022) describes the global distributed network that delivers high availability and low latency. It is primarily a connectivity view, but it confirms that engineering work continuously considers the path from clients to Exchange infrastructure.

**NetPanel: Traffic Measurement of Exchange Online Service** (Yu Chen, Liqun Li, Yu Kang, and Microsoft engineers, NSDI 2023) is the strongest recent technical description of the service's internal component structure:

- Exchange Online traffic is composed across **thousands of components**;
- each component is owned by a service team;
- measurement combines IPFIX, Event Tracing for Windows (ETW), and application logs;
- NetPanel has profiled traffic and cost composition in production; and
- measurement overhead stayed below 1% CPU and disk I/O on production servers and below 0.01% of EXO computation cores.

> Global cloud applications are composed of thousands of components ... NetPanel fuses three data sources, namely IPFIX, ETW, and application logs, to jointly measure the service traffic at the component level.
>
> — *NetPanel: Traffic Measurement of Exchange Online Service*, NSDI 2023

The paper supports a componentized operational architecture. It does **not** publish an inventory or diagram of those components, a customer partition key, or a complete failure-domain map.

## Failure units and redundancy

Perry Clarke's 2015 presentation, **“Behind the Curtain Running Exchange Online,”** describes N-way redundancy at the datacenter level:

> We made the bet on the n-way redundant we have at the data center level ... if we lose a server or we lose a rack or we lose a border router or a DC router or a whole data center has a power failure the failure mode is the same to us: we switch out to another data center.
>
> — Perry Clarke, *Microsoft Ignite 2015: Behind the Curtain Running Exchange Online*, around 16:25

That source establishes the design principle: failures are intended to look similar, and traffic can move from server/rack/router/DC scale to another data center. It is useful context for why Microsoft traffic managers can redirect a capacity unit or region, but it does not say that every component is independently isolated.

The 2011 **“Mailbox Resiliency”** talk explains Exchange's mailbox-layer unit of failure and recovery:

- Database Availability Groups (DAGs) hold active and passive mailbox database copies;
- an active manager tracks active/passive copies and their locations;
- database failover can be more granular than server failover; and
- mailbox moves can spread or transfer state across the fleet.

Perry Clarke's **“Delivering the Service”** and **“Engineering Cultural Shift to Provide Exchange Online”** describe the shift from selling on-premises software to owning uptime, incident recovery, and change outcome for the hosted service. They emphasize recovery time, telemetry, and tight feedback between alerts and engineers.

## Change units and staged deployment

The 2014 talk **“Making changes to Exchange Online at high scale”** by Rudra Mitra and Gayatri provides the clearest historical deployment model:

- a back-end change unit is a **DAG**, whose mailbox copies provide multiple copies and can absorb failure;
- a front-end change unit is a **capacity unit** that can be removed from rotation, changed, and returned;
- deployments progress from one server to tens, hundreds, and thousands;
- the change owner remains on call; and
- signals and validation determine whether the rollout advances.

> The change unit is a DAG ... and for a front-end it's basically a capacity unit which you can safely take out of rotation, make whatever change you want and put it back.
>
> — *Microsoft Exchange Conference 2014: Making Changes to Exchange Online at High Scale*, around 14:57

This is close to the 2026 report's later language. The report says the 2026 gateway fleet is divided into **capacity units**, where one unit contains compute servers and networking infrastructure. The 2014 talk does not prove that today's units use the same partition key or have the same data/state independence, but it does show that Exchange engineering already organized changes around units smaller than the whole fleet.

The same talk describes staged rollout as a safety mechanism. It is especially relevant to the 2026 report's finding that a change deployed in July could remain apparently safe for months:

- rollout stage is a guard against unknown combinations;
- each stage should listen to service signals;
- a failed stage is remediated before expansion; and
- rollout scope is part of the blast-radius boundary.

Perry Clarke's 2015 talk also says Exchange moved to a shared engineering codebase for cloud and on-premises, with cloud deployment used as the first production validation. That is historical evidence for the cloud-first engineering model, not evidence that every Windows or infrastructure update follows the same rollout path today.

## What these sources establish

Together, the engineering sources support these claims:

1. Exchange Online has separate **global ingress/front-door** infrastructure and regional/datacenter mailbox infrastructure.
2. Mailbox availability is heavily based on replicated state and database/site failover.
3. Front-end infrastructure has capacity units that can be taken out of rotation.
4. Large changes are rolled out in stages with telemetry and operator response.
5. Service health can trigger traffic redirection, throttling, rack isolation, replication tradeoffs, and datacenter switchover.
6. The backend is composed of thousands of independently owned components, measured with component-level telemetry.

## What they do not establish

- The exact process or lock involved in the November 2026 Windows defect.
- The exact partition key for 2026 gateway capacity units.
- Whether gateway capacity units are state-independent in the AWS cell sense.
- Whether user mailbox partitioning and gateway routing share the same fault boundaries.
- Whether a defective Windows update affected every capacity unit equally or only a subset of hardware/software configurations.
- The exact path used to route Teams traffic onto the Exchange gateway in November 2026.

The best safe formulation is that Exchange Online has **many of the ingredients of cell-like fault containment**—regions, front doors, DAG-based mailbox replication, and front-end capacity units—but the public sources do not prove a complete, uniform AWS-style cellular implementation across every workload.

## Sources

- [Inside Exchange Online](https://www.youtube.com/watch?v=SbYKusO2VdA) — Jeff Mealiffe, Microsoft Tech Summit, 2018
- [An Insider’s View of Exchange Online Connectivity](https://www.youtube.com/watch?v=ynMUxzZPui0) — Jeff Mealiffe, MSExchangeTeam, 2022
- [NetPanel: Traffic Measurement of Exchange Online Service](https://www.usenix.org/conference/nsdi23/presentation/chen-yu) — USENIX NSDI 2023
- [Microsoft Exchange Conference 2014: Making Changes to Exchange Online at High Scale](https://www.youtube.com/watch?v=VDzew_9bFQM) — Rudra Mitra and Gayatri, 2014
- [Microsoft Ignite 2015: Behind the Curtain Running Exchange Online](https://www.youtube.com/watch?v=dV3hYo1mZSY) — Perry Clarke, 2015
- [Mailbox Resiliency](https://www.youtube.com/watch?v=gNd7Tt2bJ7A) — MSExchangeTeam, 2011
- [Delivering the Service](https://www.youtube.com/watch?v=umFNyYaettA) — Perry Clarke, 2011
- [Engineering Cultural Shift to Provide Exchange Online](https://www.youtube.com/watch?v=AgPnYsRNKec) — Perry Clarke, 2011
