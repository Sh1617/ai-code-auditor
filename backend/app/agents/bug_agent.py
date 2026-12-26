def bug_agent(state: dict) -> dict:
    """Extract explicitly identified bug and runtime findings."""

    findings = state.get("findings", [])

    bug_findings = []

    bug_categories = {
        "bug",
        "bugs",
        "runtime",
        "runtime error"
    }

    for finding in findings:

        category = str(
            finding.get("category", "")
        ).lower()

        finding_type = str(
            finding.get("type", "")
        ).lower()

        if (
            category in bug_categories
            or finding_type in bug_categories
        ):
            bug_findings.append(finding)

    return {
        "bug_analysis": bug_findings
    }