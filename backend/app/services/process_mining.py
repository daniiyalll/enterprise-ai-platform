"""
Process Mining Service - Enterprise AI Platform (ML-048)
Discovers the actual process flow from workflow_events.csv: common paths,
bottlenecks, and process variants.

Implemented with the standard library only (csv/datetime/collections) so
the serverless deployment stays small; output shapes match the original
pm4py/pandas version.
"""
import csv
from collections import Counter, defaultdict
from datetime import datetime


def _load_cases(csv_path):
    """Return {case_id: [(timestamp, activity), ...] sorted by time}."""
    cases = defaultdict(list)
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            ts = datetime.fromisoformat(row["timestamp"])
            cases[row["case_id"]].append((ts, row["activity"]))
    for events in cases.values():
        events.sort(key=lambda e: e[0])
    return cases


def load_event_log(csv_path: str):
    return _load_cases(csv_path)


def discover_process_map(csv_path: str):
    cases = _load_cases(csv_path)
    activities = []
    dfg, start_activities, end_activities = Counter(), Counter(), Counter()
    for events in cases.values():
        acts = [a for _, a in events]
        for a in acts:
            if a not in activities:
                activities.append(a)
        if not acts:
            continue
        start_activities[acts[0]] += 1
        end_activities[acts[-1]] += 1
        for a, b in zip(acts, acts[1:]):
            dfg[(a, b)] += 1
    top_transitions = sorted(dfg.items(), key=lambda x: x[1], reverse=True)[:10]
    return {
        "total_cases": len(cases),
        "activities": activities,
        "start_activities": dict(start_activities),
        "end_activities": dict(end_activities),
        "top_transitions": [
            {"from": a, "to": b, "count": count}
            for (a, b), count in top_transitions
        ],
    }


def find_bottlenecks(csv_path: str, top_n: int = 5):
    cases = _load_cases(csv_path)
    durations = defaultdict(list)
    for events in cases.values():
        for (t1, a), (t2, b) in zip(events, events[1:]):
            durations[(a, b)].append((t2 - t1).total_seconds() / 3600)
    ranked = sorted(
        ((pair, sum(v) / len(v)) for pair, v in durations.items()),
        key=lambda x: x[1], reverse=True,
    )[:top_n]
    return [
        {"from": a, "to": b, "avg_hours": round(hours, 2)}
        for (a, b), hours in ranked
    ]


def get_case_performance(csv_path: str):
    cases = _load_cases(csv_path)
    durations, counts = [], []
    for events in cases.values():
        if not events:
            continue
        durations.append((events[-1][0] - events[0][0]).total_seconds() / 3600)
        counts.append(len(events))
    return {
        "total_cases": len(durations),
        "avg_case_duration_hours": round(sum(durations) / len(durations), 2),
        "min_case_duration_hours": round(min(durations), 2),
        "max_case_duration_hours": round(max(durations), 2),
        "avg_activities_per_case": round(sum(counts) / len(counts), 2),
    }


def get_frequent_paths(csv_path: str, top_n: int = 5):
    cases = _load_cases(csv_path)
    variants = Counter(
        " -> ".join(a for _, a in events) for events in cases.values() if events
    )
    return [
        {"path": path, "case_count": int(count)}
        for path, count in variants.most_common(top_n)
    ]


def get_summary_report(csv_path: str):
    process_map = discover_process_map(csv_path)
    return {
        "total_cases": process_map["total_cases"],
        "activities": process_map["activities"],
        "performance": get_case_performance(csv_path),
        "top_bottlenecks": find_bottlenecks(csv_path),
        "frequent_paths": get_frequent_paths(csv_path),
        "start_activities": process_map["start_activities"],
        "end_activities": process_map["end_activities"],
    }
