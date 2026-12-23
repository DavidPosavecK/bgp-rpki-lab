# Incident review · loss of reachability to R1

[Overview](../README.md) · [Lab setup](lab.md) · [Raw measurements](../results/measurements.csv)

**Impact.** R5 lost reachability to `198.51.100.1` during the conflicting announcement. The evidence covers this source and destination in the lab. We did not measure the effect on every AS.

## Diagnosis

In the [baseline table on R5](../evidence/baseline-path.png), the path ends in AS65010. During the unprotected test, [R3 had two paths](../evidence/route-selection.png). The path via R2 was `65020 65010`. The path via R4 was `65040`. FRR marked the latter as best by AS path. Both announcements covered the same /24. R4 discarded traffic to this destination via Null0.

The [first failed probe](../evidence/unprotected-ping.png) used `-w 2`, a deadline for the entire ping command. Only two requests were transmitted. The [incident probe](../evidence/incident-ping.png) used `-W 2` and sent four. Both runs lost every request. We kept their actual denominators.

## Response and verification

| Stage | Observation | Check |
| --- | --- | --- |
| Detect | R5 received zero replies in four attempts. | [Incident probe](../evidence/incident-ping.png) |
| Contain | R3 applied ROV-IN to the R4 neighbor. The conflicting announcement still appeared in the rejected routes. | [R3 filtered routes](../evidence/incident-filter.webp) |
| Recover | R3 used next hop 10.23.0.1 and validated origin AS65010. R5 received four replies. | [R3 best path](../evidence/recovered-path.webp) · [R5 probe](../evidence/recovered-ping.webp) |
| Clean up | The team withdrew the announcement and removed the discard route from R4. R5 still received four replies. | [Final R5 probe](../evidence/cleanup-ping.png) |

The selected route and filtered route answer different questions. One shows where R3 forwards packets. The other shows what R3 rejected. The ping verifies that traffic can also return.

## Independent comparison

In a separate run, [ROV filtered the unauthorized origin](../evidence/rov-filter.webp) and [all four requests succeeded](../evidence/rov-ping.webp). The [static filter](../evidence/as-path-filter.png) also produced [four replies](../evidence/as-path-ping.png). A filter tied to a known AS requires maintenance when peers or their legitimate prefixes change.

To measure convergence in a future run, record the time of the policy change, the time each router selects a stable path and the time consecutive probes begin succeeding. The recorded mean RTT measures individual round trips only.
