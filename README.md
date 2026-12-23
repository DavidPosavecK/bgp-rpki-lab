# BGP origin validation in GNS3

[Hrvatski sažetak](docs/hr.md) · [Lab setup](docs/lab.md) · [Incident review](docs/incident.md) · [Measurements](results/measurements.csv)

**Can a router restore reachability while a conflicting announcement is still active?** In this five-AS lab, R5 received **0 of 4** ping replies during the incident. After R3 applied inbound Route Origin Validation (ROV), R5 received **4 of 4**. R4 was still announcing the prefix. We withdrew that announcement in a separate cleanup step.

![GNS3 topology with R1 and R2 on the left, central R3 labelled FRR-RPKI-1, R4 below, R5 above and Routinator to the right](evidence/topology.png)

R1 (AS65010) originates `198.51.100.0/24`. R5 probes R1 through R3, labelled **FRR-RPKI-1** in GNS3. R3 also learns the same prefix from R4 (AS65040). Routinator supplies R3 with the lab's local authorization over RTR.

## What changed on R3?

| Observation | Evidence |
| --- | --- |
| With both paths available, R3 selected the shorter path through AS65040. R4 discarded traffic to the prefix via Null0. | [R3 route selection](evidence/route-selection.png) |
| The local validation record authorized only AS65010 for this /24. R3 rejected the conflicting route from R4. | [RTR cache](evidence/rtr-cache.png) · [Rejected route](evidence/incident-filter.webp) |
| R3 selected the path through AS65020 to AS65010. Replies reached R5 again. | [Selected path](evidence/recovered-path.webp) · [Ping](evidence/recovered-ping.webp) |

## Results

Each row links to the original ping output from R5. The first four rows cover separate comparison tests. The last three follow the incident through recovery and cleanup.

| Test | Replies / sent | Loss | Mean RTT |
| --- | ---: | ---: | ---: |
| [Baseline](evidence/baseline-ping.png) | 4/4 | 0% | 1.683 ms |
| [Conflicting origin, no filter](evidence/unprotected-ping.png) | 0/2 | 100% | — |
| [ROV policy](evidence/rov-ping.webp) | 4/4 | 0% | 1.830 ms |
| [Static AS_PATH policy](evidence/as-path-ping.png) | 4/4 | 0% | 2.139 ms |
| [Incident before mitigation](evidence/incident-ping.png) | 0/4 | 100% | — |
| [ROV restored, announcement active](evidence/recovered-ping.webp) | 4/4 | 0% | 2.493 ms |
| [After withdrawal](evidence/cleanup-ping.png) | 4/4 | 0% | 2.716 ms |

The [ROV policy](configs/policies/R3-rov.conf) checks origin authorization against a [local SLURM assertion](configs/routinator/slurm.json). The separate [AS_PATH policy](configs/policies/R3-as-path.conf) rejects paths ending in AS65040 from one neighbor, including any legitimate prefixes it originates. Both restored reachability in this test. Only ROV used a prefix-specific authorization.

**Scope.** These short samples show reachability. They cannot establish convergence time or a performance ranking. The lab used a local assertion in place of a publicly signed ROA. The experiment covered origin validation only.

## Inspect the project

- [Build the baseline](docs/lab.md) using the [five reconstructed FRRouting configurations](configs/baseline/).
- [Review the incident](docs/incident.md) and follow the route changes alongside the ping results.
- Run the offline consistency check from the repository root with Python 3.9 or later.

```sh
python3 tools/check_lab.py
```

On Windows, use `py -3 tools/check_lab.py`. The checker reads local files only. It checks peer addresses, origin authorization and measurement records. It does not start GNS3 or test a live router.

## Project context

*Enhancing Internet Routing Security* was a four-person university project for the Information Systems Security course. This portfolio edition documents the team's lab results. It includes configuration examples and evidence for review. The original VM, container images and GNS3 snapshots are excluded.
