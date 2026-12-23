# Lab setup and verification

[Overview](../README.md) · [GNS3 screenshot](../evidence/topology.png) · [Incident review](incident.md)

The original setup used Windows, VirtualBox and an Ubuntu guest running a local GNS3 server. Docker hosted five FRRouting 10.3 nodes and a Routinator instance. R3 used an FRR build with the RPKI module (`frr-rpki-rtrlib`, `bgpd -M rpki`). This guide assumes those images and services are available. The files are reconstructed examples from the report, not a GNS3 appliance export.

## 1. Build an isolated baseline

Use internal GNS3 links only. Keep the routers disconnected from external peers and production networks. The baseline uses permissive eBGP defaults for this isolated exercise.

| Node | AS | Responsibility | FRR input |
| --- | ---: | --- | --- |
| R1 | 65010 | Authorized origin, loopback 198.51.100.1/24 | [R1.conf](../configs/baseline/R1.conf) |
| R2 | 65020 | Transit between R1 and R3 | [R2.conf](../configs/baseline/R2.conf) |
| R3 | 65030 | Policy enforcement, shown as FRR-RPKI-1 | [R3.conf](../configs/baseline/R3.conf) |
| R4 | 65040 | Peer with no network statement in the baseline | [R4.conf](../configs/baseline/R4.conf) |
| R5 | 65050 | Probe source, loopback 203.0.113.5/24 | [R5.conf](../configs/baseline/R5.conf) |

| Link | First endpoint | Second endpoint |
| --- | --- | --- |
| R1–R2 | R1 eth0 10.12.0.1/30 | R2 eth0 10.12.0.2/30 |
| R2–R3 | R2 eth1 10.23.0.1/30 | R3 eth0 10.23.0.2/30 |
| R3–R4 | R3 eth1 10.34.0.1/30 | R4 eth0 10.34.0.2/30 |
| R3–R5 | R3 eth2 10.35.0.1/30 | R5 eth0 10.35.0.2/30 |
| R3–Routinator | R3 eth3 10.36.0.1/30 | Routinator eth0 10.36.0.2/30 |

On clean lab nodes, enable IPv4 forwarding and the FRR zebra and bgpd daemons. Check interface names before entering each node's file in `vtysh` configuration mode. Return to privileged mode with `end`. Set the Routinator interface address separately. The validator uses RTR, so it has no BGP session.

## 2. Confirm bidirectional reachability

In `vtysh` on R3 and R5, check the neighbors and selected route.

```text
show bgp ipv4 unicast summary
show bgp ipv4 unicast 198.51.100.0/24
show ip route 198.51.100.0/24
```

R3 should have three established peers. R5 should see [65030 65020 65010](../evidence/baseline-path.png). Check that R1 has a return route to `203.0.113.0/24`. Run the following in the R5 Linux shell.

```sh
ping -c 4 -W 2 -I 203.0.113.5 198.51.100.1
```

Save the working configurations and a baseline snapshot before testing different policies. The published baseline starts with no conflicting announcement. The conflicting state is documented through [captured outputs](incident.md).

## 3. Verify origin validation

Load [slurm.json](../configs/routinator/slurm.json) through Routinator's local exceptions setting and expose its RTR listener on the lab link at `10.36.0.2:3323`. Apply [R3-rov.conf](../configs/policies/R3-rov.conf) to R3 in configuration mode. After leaving configuration mode, check the data before drawing conclusions.

```text
show rpki cache-connection
show rpki prefix-table
show route-map ROV-IN
show bgp ipv4 unicast neighbors 10.34.0.2 filtered-routes
```

Look for a [connected cache and the /24 record for AS65010](../evidence/rtr-cache.png). The policy applies only to inbound updates from R4. It denies Invalid and permits remaining routes, including NotFound. A connected cache alone does not demonstrate that a route was rejected. In the clean baseline there is no conflicting route to filter.

## 4. Compare the static policy separately

Return to the baseline before reviewing [R3-as-path.conf](../configs/policies/R3-as-path.conf). The access list matches an origin at the end of the path. The route map denies matching updates. Check `show route-map ASPATH-IN` and the selected prefix on R3. Use the same source address on R5 for all reachability checks.

## References

- [FRRouting 10.3 BGP documentation](https://docs.frrouting.org/en/stable-10.3/bgp.html)
- [Local RPKI exceptions in RFC 8416](https://www.rfc-editor.org/rfc/rfc8416.html)
- [Routinator documentation](https://routinator.docs.nlnetlabs.nl/en/stable/)
