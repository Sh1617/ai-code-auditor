def quality_agent(state: dict) -> dict:
    """Extract code quality findings from Ruff."""

    findings = state.get("findings", [])

    quality_findings = []

    for finding in findings:

        scanner = str(
            finding.get("scanner", "")
        ).lower()

        if scanner == "ruff":
            quality_findings.append(finding)

    return {
        "quality_analysis": quality_findings
    }