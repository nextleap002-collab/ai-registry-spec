#!/usr/bin/env python3
"""
AI Registry — Agent Lister
Lists all registered agents with key metadata.

Usage:
    python list_agents.py --registry examples/
    python list_agents.py --registry examples/ --status production
    python list_agents.py --registry examples/ --risk high
"""

import argparse
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("Error: PyYAML required. Run: pip install pyyaml")
    sys.exit(1)


STATUS_EMOJI = {
    "proposed": "📝",
    "under_review": "🔍",
    "approved": "✅",
    "staging": "🧪",
    "production": "🚀",
    "suspended": "⏸️",
    "retired": "🗃️",
    "rejected": "❌",
    "withdrawn": "↩️",
}

RISK_COLOUR = {
    "low": "low",
    "medium": "MED",
    "high": "HIGH",
    "critical": "CRIT",
}


def get_nested(d, path):
    keys = path.split(".")
    val = d
    for k in keys:
        if not isinstance(val, dict) or k not in val:
            return None
        val = val[k]
    return val


def load_agents(registry_dir: str, status_filter=None, risk_filter=None):
    agents = []
    for f in sorted(Path(registry_dir).glob("*.yaml")):
        try:
            with open(f) as fh:
                config = yaml.safe_load(fh)
            if not config or "agent" not in config:
                continue

            status = get_nested(config, "agent.status") or "unknown"
            risk = get_nested(config, "classification.risk_level") or "?"

            if status_filter and status != status_filter:
                continue
            if risk_filter and risk != risk_filter:
                continue

            agents.append({
                "file": f.name,
                "id": get_nested(config, "agent.id") or "?",
                "name": get_nested(config, "agent.name") or "?",
                "version": get_nested(config, "agent.version") or "?",
                "status": status,
                "risk": risk,
                "team": get_nested(config, "owner.team") or "?",
                "score": get_nested(config, "governance.agent_score"),
                "next_review": get_nested(config, "governance.next_review"),
            })
        except Exception as e:
            print(f"Warning: could not parse {f.name}: {e}", file=sys.stderr)

    return agents


def render_table(agents):
    if not agents:
        print("No agents found matching criteria.")
        return

    print(f"\n{'ID':<22} {'NAME':<35} {'VER':<8} {'STATUS':<14} {'RISK':<6} {'SCORE':<7} {'TEAM'}")
    print("-" * 110)

    for a in agents:
        emoji = STATUS_EMOJI.get(a["status"], "?")
        risk_label = RISK_COLOUR.get(a["risk"], a["risk"])
        score = f"{a['score']:.1f}" if a["score"] else "  N/A"
        print(
            f"{a['id']:<22} "
            f"{a['name'][:33]:<35} "
            f"{a['version']:<8} "
            f"{emoji} {a['status']:<12} "
            f"{risk_label:<6} "
            f"{score:<7} "
            f"{a['team']}"
        )

    print(f"\nTotal: {len(agents)} agent(s)\n")


def main():
    parser = argparse.ArgumentParser(description="AI Registry Agent Lister")
    parser.add_argument("--registry", default="examples/", help="Registry directory")
    parser.add_argument("--status", help="Filter by status")
    parser.add_argument("--risk", help="Filter by risk level")
    args = parser.parse_args()

    agents = load_agents(args.registry, args.status, args.risk)
    render_table(agents)


if __name__ == "__main__":
    main()
