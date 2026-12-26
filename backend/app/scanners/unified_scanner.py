
from pathlib import Path

from app.scanners.secret_scanner import scan_secrets
from app.scanners.static_analyzer import scan_static_analysis
from app.scanners.code_quality_scanner import scan_code_quality
from app.services.ai_analyzer import analyze_findings
from app.services.ai_sanitizer import redact_sensitive_data


AI_BATCH_SIZE = 20


SEVERITY_PRIORITY = {
    "CRITICAL": 4,
    "HIGH": 3,
    "MEDIUM": 2,
    "LOW": 1
}

CONFIDENCE_PRIORITY = {
    "HIGH": 3,
    "MEDIUM": 2,
    "LOW": 1,
    "UNKNOWN": 0
}


def prioritize_findings(findings):
    """Sort findings by severity first, then confidence."""

    return sorted(
        findings,
        key=lambda finding: (
            SEVERITY_PRIORITY.get(
                str(finding.get("severity", "LOW")).upper(),
                0
            ),
            CONFIDENCE_PRIORITY.get(
                str(finding.get("confidence", "UNKNOWN")).upper(),
                0
            )
        ),
        reverse=True
    )


def assign_risk_priority(finding):
    """Assign a risk-priority label based on severity."""

    severity = str(
        finding.get("severity", "LOW")
    ).upper()

    if severity == "CRITICAL":
        return "URGENT"

    if severity == "HIGH":
        return "HIGH PRIORITY"

    if severity == "MEDIUM":
        return "NORMAL"

    return "LOW PRIORITY"


def sanitize_response(data):
    """Recursively sanitize sensitive values in API response data."""

    if isinstance(data, dict):
        return {
            key: sanitize_response(value)
            for key, value in data.items()
        }

    if isinstance(data, list):
        return [
            sanitize_response(item)
            for item in data
        ]

    if isinstance(data, str):
        return redact_sensitive_data(data)

    return data


def run_unified_scan(repository_path: str):

    root = Path(repository_path).resolve()

    if not root.exists() or not root.is_dir():
        raise ValueError("Repository directory does not exist")

    # 1. Secret detection
    secret_result = scan_secrets(str(root))

    # 2. Security analysis: Bandit + Semgrep
    static_result = scan_static_analysis(str(root))

    # 3. Code quality analysis: Ruff
    quality_result = scan_code_quality(str(root))

    # 4. Combine all findings
    all_findings = (
        secret_result.get("findings", [])
        + static_result.get("findings", [])
        + quality_result.get("findings", [])
    )

    # 5. Prioritize findings
    all_findings = prioritize_findings(all_findings)

    # 6. Assign risk-priority labels
    for finding in all_findings:
        finding["risk_priority"] = assign_risk_priority(finding)

    # 7. Count findings by severity
    severity_summary = {
        "CRITICAL": 0,
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0
    }

    for finding in all_findings:
        severity = str(
            finding.get("severity", "LOW")
        ).upper()

        if severity in severity_summary:
            severity_summary[severity] += 1

    # 8. Gemini AI batch analysis
    ai_analysis = {
        "status": "not_started",
        "total_findings": len(all_findings),
        "analyzed_findings": 0,
        "skipped_findings": len(all_findings),
        "results": [],
        "error": None
    }

    if all_findings:

        all_ai_results = []
        analyzed_count = 0
        failed_batches = 0

        for start in range(0, len(all_findings), AI_BATCH_SIZE):

            batch = all_findings[
                start:start + AI_BATCH_SIZE
            ]

            try:
                batch_results = analyze_findings(batch)

                if len(batch_results) != len(batch):
                    raise ValueError(
                        "AI result count does not match batch size."
                    )

                # Attach AI analysis to corresponding findings
                for finding, analysis in zip(batch, batch_results):
                    finding["ai_analysis"] = analysis

                all_ai_results.extend(batch_results)
                analyzed_count += len(batch_results)

            except Exception:
                failed_batches += 1

        skipped_count = len(all_findings) - analyzed_count

        if failed_batches == 0:
            status = "completed"
            error = None
        elif analyzed_count > 0:
            status = "partial"
            error = (
                "Some AI analysis batches failed. "
                "Scanner results are still available."
            )
        else:
            status = "failed"
            error = (
                "Gemini AI analysis failed. "
                "Scanner results are still available."
            )

        ai_analysis.update({
            "status": status,
            "analyzed_findings": analyzed_count,
            "skipped_findings": skipped_count,
            "results": all_ai_results,
            "error": error
        })

    else:
        ai_analysis["status"] = "completed"

    # 9. Build final response
    final_response = {
        "repository_path": str(root),
        "scanner": "Unified Code Auditor",
        "total_findings": len(all_findings),
        "severity_summary": severity_summary,
        "scanner_results": {
            "secret_detection": secret_result,
            "static_analysis": static_result,
            "code_quality": quality_result
        },
        "ai_analysis": ai_analysis,
        "findings": all_findings
    }

    # 10. Sanitize every string before returning the response
    return sanitize_response(final_response)
