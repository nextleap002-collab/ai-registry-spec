#!/usr/bin/env python3
"""
AI Registry — Agent Registration Validator
Validates an agent registration YAML file against required fields
and lifecycle state rules.

Usage:
    python validate_agent.py --file examples/claims_agent_registration.yaml
    python validate_agent.py --file examples/claims_agent_registration.yaml --strict
"""

import argparse
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("Error: PyYAML required. Run: pip install pyyaml")
    sys.exit(1)


REQUIRED_FIELDS_BY_STATE = {
    "proposed": [
        "agent.id", "agent.name", "agent.description",
        "owner.team", "owner.pm",
        "classification.type", "classification.risk_level",
        "classification.data_sensitivity",
    ],
    "under_review": [
        "governance.governance_ticket",
        "human_oversight.autonomy_level",
        "human_oversight.fallback_procedure",
        "evaluation.primary_metric",
    ],
    "approved": [
        "governance.approved_by", "governance.approval_date",
        "governance.next_review",
    ],
    "production": [
        "governance.agent_score", "governance.last_reviewed",
    ],
}

VALID_VALUES = {
    "classification.type": ["prediction", "generation", "action", "orchestrator", "hybrid"],
    "classification.risk_level": ["low", "medium", "high", "critical"],
    "classification.data_sensitivity": ["public", "internal", "confidential", "pii", "phi"],
    "human_oversight.autonomy_level": ["supervised", "semi-autonomous", "autonomous"],
    "agent.status": ["proposed", "under_review", "approved", "staging",
                     "production", "suspended", "retired", "rejected", "withdrawn"],
}


def get_nested(d: dict, path: str):
    keys = path.split(".")
    val = d
    for k in keys:
        if not isinstance(val, dict) or k not in val:
            return None
        val = val[k]
    return val


def validate(config: dict, strict: bool = False) -> tuple[list, list]:
    errors = []
    warnings = []

    status = get_nested(config, "agent.status") or "proposed"

    # Check required fields for current state and all prior states
    state_order = ["proposed", "under_review", "approved", "staging", "production"]
    current_idx = state_order.index(status) if status in state_order else 0

    for i, state in enumerate(state_order[:current_idx + 1]):
        for field in REQUIRED_FIELDS_BY_STATE.get(state, []):
            val = get_nested(config, field)
            if val is None or val == "" or val is False and state != "proposed":
                errors.append(f"Missing required field for state '{state}': {field}")

    # Check valid enum values
    for field, valid in VALID_VALUES.items():
        val = get_nested(config, field)
        if val and val not in valid:
            errors.append(f"Invalid value '{val}' for {field}. Must be one of: {valid}")

    # Warnings (strict mode only)
    if strict:
        if not get_nested(config, "owner.slack_channel"):
            warnings.append("No Slack channel defined — recommended for incident response")
        if not get_nested(config, "human_oversight.escalation_triggers"):
            warnings.append("No escalation triggers defined — consider adding")
        if get_nested(config, "classification.risk_level") in ["high", "critical"]:
            if not get_nested(config, "governance.compliance_checks.legal_review"):
                warnings.append("High/critical risk agent should have legal review completed")

    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description="AI Registry Agent Validator")
    parser.add_argument("--file", required=True, help="Path to agent registration YAML")
    parser.add_argument("--strict", action="store_true", help="Enable additional warnings")
    args = parser.parse_args()

    with open(args.file) as f:
        config = yaml.safe_load(f)

    agent_name = get_nested(config, "agent.name") or args.file
    agent_status = get_nested(config, "agent.status") or "unknown"

    print(f"\nValidating: {agent_name}")
    print(f"Status:     {agent_status}")
    print("-" * 50)

    errors, warnings = validate(config, args.strict)

    if errors:
        print(f"❌ {len(errors)} error(s) found:\n")
        for e in errors:
            print(f"  • {e}")
    else:
        print("✅ All required fields present")

    if warnings:
        print(f"\n⚠️  {len(warnings)} warning(s):\n")
        for w in warnings:
            print(f"  • {w}")

    print()
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
