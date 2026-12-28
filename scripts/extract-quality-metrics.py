#!/usr/bin/env python3

import json
import xml.etree.ElementTree as ET
from pathlib import Path

OUTPUT = Path("quality/metrics.json")

metrics = {
    "jacoco": {
        "lines": None,
        "branches": None,
        "coveredLines": None,
        "totalLines": None
    },
    "spotbugs": {
        "total": None,
        "high": None,
        "medium": None,
        "low": None
    }
}


def coverage(counter):
    if counter is None:
        return None

    covered = int(counter.get("covered", 0))
    missed = int(counter.get("missed", 0))

    total = covered + missed

    if total == 0:
        return None

    return round(covered * 100 / total, 2)


# JaCoCo
jacoco = Path("target/site/jacoco/jacoco.xml")

if jacoco.exists():
    root = ET.parse(jacoco).getroot()

    counters = {
        item.get("type"): item
        for item in root.findall("counter")
    }

    lines = counters.get("LINE")

    metrics["jacoco"]["lines"] = coverage(lines)
    metrics["jacoco"]["branches"] = coverage(
        counters.get("BRANCH")
    )

    if lines is not None:
        covered = int(lines.get("covered", 0))
        missed = int(lines.get("missed", 0))

        metrics["jacoco"]["coveredLines"] = covered
        metrics["jacoco"]["totalLines"] = covered + missed


# SpotBugs
spotbugs_candidates = [
    Path("target/spotbugsXml.xml"),
    Path("target/spotbugs.xml"),
    Path("target/site/spotbugs.xml")
]

spotbugs = next(
    (path for path in spotbugs_candidates if path.exists()),
    None
)

if spotbugs:
    root = ET.parse(spotbugs).getroot()

    bugs = root.findall(".//BugInstance")

    high = 0
    medium = 0
    low = 0

    for bug in bugs:
        rank_value = bug.get("rank")

        if rank_value is not None:
            rank = int(rank_value)

            if rank <= 4:
                high += 1
            elif rank <= 9:
                medium += 1
            else:
                low += 1
        else:
            priority = int(bug.get("priority", 2))

            if priority == 1:
                high += 1
            elif priority == 2:
                medium += 1
            else:
                low += 1

    metrics["spotbugs"] = {
        "total": len(bugs),
        "high": high,
        "medium": medium,
        "low": low
    }


OUTPUT.parent.mkdir(parents=True, exist_ok=True)

OUTPUT.write_text(
    json.dumps(metrics, indent=2),
    encoding="utf-8"
)

print("Métricas de qualidade extraídas:")
print(json.dumps(metrics, indent=2))
