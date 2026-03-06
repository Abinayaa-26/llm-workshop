"""Report formatting."""
from drift_engine import DriftReport, DriftItem

TYPE_EMOJI = {
    "CONTRADICTION": "🔴",
    "MODIFICATION": "🟡",
    "ADDITION": "🟢",
    "REMOVAL": "🟠",
}


def format_drift_report(report: DriftReport) -> str:
    lines = ["=" * 60, "KNOWLEDGE DRIFT REPORT", "=" * 60, "", report.summary, ""]
    for i, item in enumerate(report.items, 1):
        emoji = TYPE_EMOJI.get(item.type.upper(), "▪️")
        lines.extend([f"[{i}] {emoji} {item.type}", f"Old: {item.old_text or '(none)'}", f"New: {item.new_text or '(none)'}", f"Impact: {item.impact}", f"Action: {item.action_needed}", ""])
    return "\n".join(lines)
