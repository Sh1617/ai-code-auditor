def security_agent(state: dict) -> dict:
    """Extract security-related findings from scanner results."""

    findings = state.get("findings", [])

    security_findings = []

    for finding in findings:

        scanner = str(
            finding.get("scanner", "")
        ).lower()

        finding_type = str(
            finding.get("type", "")
        ).lower()

        if (
            scanner in {"bandit", "semgrep"}
            or finding_type == "sensitive information"
        ):
            security_findings.append(finding)

    return {
        "security_analysis": security_findings
    }