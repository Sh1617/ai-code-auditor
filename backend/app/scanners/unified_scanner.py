
from pathlib import Path

from app.scanners.secret_scanner import scan_secrets
from app.scanners.static_analyzer import scan_static_analysis
from app.scanners.code_quality_scanner import scan_code_quality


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

    # Combine all findings
    all_findings = (
        secret_result.get("findings", [])
        + static_result.get("findings", [])
        + quality_result.get("findings", [])
    )

    # Count findings by severity
    severity_summary = {
        "CRITICAL": 0,
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0
    }

    for finding in all_findings:
        severity = finding.get("severity", "LOW").upper()

        if severity in severity_summary:
            severity_summary[severity] += 1

    return {
        "repository_path": str(root),
        "scanner": "Unified Code Auditor",
        "total_findings": len(all_findings),
        "severity_summary": severity_summary,
        "scanner_results": {
            "secret_detection": secret_result,
            "static_analysis": static_result,
            "code_quality": quality_result
        },
        "findings": all_findings
    }

from pathlib import Path

from app.scanners.secret_scanner import scan_secrets
from app.scanners.static_analyzer import scan_static_analysis
from app.scanners.code_quality_scanner import scan_code_quality
from app.services.ai_analyzer import analyze_findings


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

    # 5. Count findings by severity
    severity_summary = {
        "CRITICAL": 0,
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0
    }

    for finding in all_findings:
        severity = finding.get("severity", "LOW").upper()

        if severity in severity_summary:
            severity_summary[severity] += 1

    # 6. Gemini AI analysis
    ai_analysis = {
        "status": "not_started",
        "total_findings": len(all_findings),
        "analyzed_findings": 0,
        "skipped_findings": len(all_findings),
        "results": [],
        "error": None
    }

    if all_findings:

        findings_to_analyze = all_findings[:20]

        try:
            ai_results = analyze_findings(findings_to_analyze)

            # Attach AI explanations to corresponding findings
            for finding, analysis in zip(
                findings_to_analyze,
                ai_results
            ):
                finding["ai_analysis"] = analysis

            analyzed_count = len(ai_results)

            ai_analysis.update({
                "status": "completed",
                "analyzed_findings": analyzed_count,
                "skipped_findings": (
                    len(all_findings) - analyzed_count
                ),
                "results": ai_results
            })

        except Exception:
            ai_analysis.update({
                "status": "failed",
                "error": "Gemini AI analysis failed. Scanner results are still available."
            })

    else:
        ai_analysis["status"] = "completed"

    # 7. Final response
    return {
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
