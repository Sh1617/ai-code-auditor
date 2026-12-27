
import json
import shutil
import subprocess
from pathlib import Path
from app.services.ai_sanitizer import redact_sensitive_data


IGNORED_DIRS = {
    ".git",
    "node_modules",
    "venv",
    ".venv",
    "__pycache__",
    "dist",
    "build"
}


def get_safe_snippet(code):
    """Redact sensitive values before displaying source code."""

    if not code:
        return ""

    return redact_sensitive_data(code)[:300]


def run_bandit(repository_path):
    """Run Bandit security analysis on Python files."""

    if not shutil.which("bandit"):
        return {
            "status": "unavailable",
            "findings": [],
            "error": "Bandit is not installed or not available in PATH."
        }

    command = [
        "bandit",
        "-r",
        str(repository_path),
        "-f",
        "json",
        "-q",
        "-x",
        ",".join(IGNORED_DIRS)
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=120,
            shell=False
        )

        data = json.loads(result.stdout or "{}")
        findings = []

        for item in data.get("results", []):
            file_path = Path(item.get("filename", ""))

            try:
                relative_file = file_path.resolve().relative_to(
                    repository_path
                ).as_posix()
            except (ValueError, OSError):
                relative_file = file_path.name

            findings.append({
                "scanner": "Bandit",
                "issue": item.get("test_name", "Security Issue"),
                "severity": item.get("issue_severity", "LOW"),
                "confidence": item.get("issue_confidence", "LOW"),
                "file": relative_file,
                "line": item.get("line_number"),
                "code_snippet": get_safe_snippet(
                    item.get("code", "")
                ),
                "description": redact_sensitive_data(
                    item.get("issue_text", "")
                ),
                "recommendation": redact_sensitive_data(
                    "Review this code and follow secure Python coding practices."
                ),
            })

        return {
            "status": "completed",
            "findings": findings,
            "error": None
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "failed",
            "findings": [],
            "error": "Bandit scan timed out."
        }

    except (json.JSONDecodeError, OSError) as error:
        return {
            "status": "failed",
            "findings": [],
            "error": str(error)
        }


def run_semgrep(repository_path):
    """Run Semgrep security analysis."""

    if not shutil.which("semgrep"):
        return {
            "status": "unavailable",
            "findings": [],
            "error": "Semgrep is not installed or not available in PATH."
        }

    command = [
        "semgrep",
        "scan",
        "--config",
        "auto",
        "--json",
        "--quiet",
        "--metrics=off",
        str(repository_path)
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=180,
            shell=False
        )

        data = json.loads(result.stdout or "{}")
        findings = []

        for item in data.get("results", []):
            file_path = Path(item.get("path", ""))

            try:
                relative_file = file_path.resolve().relative_to(
                    repository_path
                ).as_posix()
            except (ValueError, OSError):
                relative_file = file_path.name

            extra = item.get("extra", {})
            start = item.get("start", {})

            findings.append({
                "scanner": "Semgrep",
                "issue": item.get("check_id", "Code Issue"),
                "severity": extra.get("severity", "WARNING"),
                "confidence": extra.get(
                    "metadata", {}
                ).get("confidence", "UNKNOWN"),
                "file": relative_file,
                "line": start.get("line"),
                "code_snippet": get_safe_snippet(
                    extra.get("lines", "")
                ),
               "description": redact_sensitive_data(
                    extra.get("message", "")
                ),
                "recommendation": redact_sensitive_data(
                    extra.get("metadata", {}).get(
                        "fix", "Review the issue and apply a secure coding fix."
                    )
                )
            })

        return {
            "status": "completed",
            "findings": findings,
            "error": None
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "failed",
            "findings": [],
            "error": "Semgrep scan timed out."
        }

    except (json.JSONDecodeError, OSError) as error:
        return {
            "status": "failed",
            "findings": [],
            "error": str(error)
        }


def scan_static_analysis(repository_path):
    """Run Bandit and Semgrep and combine their findings."""

    root = Path(repository_path).resolve()

    if not root.exists() or not root.is_dir():
        raise ValueError("Repository directory does not exist")

    bandit_result = run_bandit(root)
    semgrep_result = run_semgrep(root)

    all_findings = (
        bandit_result["findings"]
        + semgrep_result["findings"]
    )

    return {
        "scanner": "Static Code Analysis",
        "total_findings": len(all_findings),
        "bandit": bandit_result,
        "semgrep": semgrep_result,
        "findings": all_findings
    }
