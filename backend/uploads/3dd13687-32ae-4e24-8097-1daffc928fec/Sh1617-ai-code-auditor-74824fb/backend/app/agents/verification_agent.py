
def verification_agent(state: dict) -> dict:
    """Combine agent outputs and remove duplicate findings."""

    security_findings = state.get("security_analysis", [])
    bug_findings = state.get("bug_analysis", [])
    quality_findings = state.get("quality_analysis", [])

    combined_findings = (
        security_findings
        + bug_findings
        + quality_findings
    )

    verified_findings = []
    seen = set()

    for finding in combined_findings:

        identity = (
            str(finding.get("file", "")),
            str(finding.get("line", "")),
            str(finding.get("issue", ""))
        )

        if identity not in seen:
            seen.add(identity)
            verified_findings.append(finding)

    return {
        "verification_results": verified_findings
    }
