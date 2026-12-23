"""Offline checks for the documented five-router lab. No network access."""
import csv
import json
import re
from ipaddress import ip_interface
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configs"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_routers():
    links = set()
    addresses = {}
    configs = {}
    for number in range(1, 6):
        name = f"R{number}"
        data = (CONFIG / "baseline" / f"{name}.conf").read_text(encoding="utf-8")
        asn = 65000 + 10 * number
        require(f"router bgp {asn}" in data.splitlines(), f"Wrong AS on {name}")
        configs[asn] = data
        for cidr in re.findall(r"ip address (\S+)", data):
            iface = ip_interface(cidr)
            require(iface.ip not in addresses, f"Duplicate IP {iface.ip}")
            addresses[iface.ip] = (asn, iface.network)
    for asn, data in configs.items():
        for ip, remote in re.findall(r"neighbor (\S+) remote-as (\d+)", data):
            target = ip_interface(ip).ip
            neighbor, network = addresses[target]
            require(neighbor == int(remote), f"Peer ASN mismatch at {ip}")
            local = [addr for addr, owner in addresses.items() if owner == (asn, network)]
            require(len(local) == 1, f"Missing or ambiguous source for {ip}")
            reverse = f"neighbor {local[0]} remote-as {asn}"
            require(reverse in configs[neighbor], f"Missing reverse peer for {ip}")
            links.add(tuple(sorted((asn, neighbor))))
    require(links == {(65010, 65020), (65020, 65030), (65030, 65040), (65030, 65050)},
            "Unexpected peering topology")
    require("network 203.0.113.0/24" in configs[65050], "Missing return route announcement")
    require("network 198.51.100.0/24" not in configs[65040], "Check R4 baseline")
    slurm = json.loads((CONFIG / "routinator/slurm.json").read_text(encoding="utf-8"))
    records = slurm["locallyAddedAssertions"]["prefixAssertions"]
    require(records == [dict(prefix="198.51.100.0/24", asn=65010, maxPrefixLength=24)],
            "Unexpected local authorization")
    require("network " + records[0]["prefix"] in configs[records[0]["asn"]],
            "Missing authorized network")
    print("OK  5 routers, 4 reciprocal peerings, local origin and return prefix")


def check_results():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    with (ROOT / "results/measurements.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    expected = "baseline unprotected rov as-path incident recovered cleanup".split()
    require([r["scenario"] for r in rows] == expected, "Unexpected test sequence")
    for row in rows:
        path = row["evidence"]
        name = row["scenario"]
        require((ROOT / path).is_file() and Path(path).stem == name + "-ping",
                f"Check evidence for {name}")
        sent, received = int(row["sent"]), int(row["received"])
        loss = int(row["loss_percent"])
        require(0 <= received <= sent and sent > 0, f"Bad counts for {name}")
        require(loss * sent == (sent - received) * 100, f"Bad loss for {name}")
        rtt = row["mean_rtt_ms"]
        require((received == 0 and not rtt) or (received > 0 and float(rtt) > 0),
                f"Bad RTT for {name}")
        mean = rtt + " ms" if rtt else "—"
        require(f"]({path}) | {received}/{sent} | {loss}% | {mean} |" in readme,
                f"README and CSV disagree for {name}")
    print("OK  7 measurements, loss calculations, README values and evidence paths")


def check_links():
    for doc in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
            if not link.startswith(("https://", "http://")):
                require((doc.parent / link).exists(), f"Broken link in {doc.name}: {link}")
    print("OK  Local Markdown links")


if __name__ == "__main__":
    check_routers()
    check_results()
    check_links()
