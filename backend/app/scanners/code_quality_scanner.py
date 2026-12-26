
import json
import shutil
import subprocess
from pathlib import Path


def scan_code_quality(repository_path: str):

    root = Path(repository_path).resolve()

    if not root.exists() or not root.is_dir():
        raise ValueError("Repository directory does not exist")

    if not shutil.which("ruff"):
        return {
            "scanner": "Ruff Code Quality Scanner",
            "status": "unavailable",
            "total_findings": 0,
            "findings": [],
            "error": "Ruff is not installed or not available in PATH."
        }

    command = [
        "ruff",
        "check",
        "--output-format",
        "json",
        "--no-cache",
        str(root)
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=120,
            shell=False
        )

        # Ruff returns exit code 1 when it finds issues.
        # This is not necessarily a scanner failure.
        if result.returncode not in (0, 1):
            return {
                "scanner": "Ruff Code Quality Scanner",
                "status": "failed",
                "total_findings": 0,
                "findings": [],
                "error": result.stderr[:1000]
            }

        data = json.loads(result.stdout or "[]")

        findings = []

        for item in data:

            file_path = Path(item.get("filename", ""))

            try:
                relative_file = file_path.resolve().relative_to(
                    root
                ).as_posix()
            except (ValueError, OSError):
                relative_file = file_path.name

            location = item.get("location", {})

            findings.append({
                "scanner": "Ruff",
                "issue": item.get("code", "Code Quality Issue"),
                "severity": "MEDIUM",
                "file": relative_file,
                "line": location.get("row"),
                "column": location.get("column"),
                "description": item.get("message", ""),
                "recommendation": (
                    item.get("fix", {}).get("message")
                    if item.get("fix")
                    else "Review the code and fix the reported issue."
                )
            })

        return {
            "scanner": "Ruff Code Quality Scanner",
            "status": "completed",
            "total_findings": len(findings),
            "findings": findings,
            "error": None
        }

    except subprocess.TimeoutExpired:
        return {
            "scanner": "Ruff Code Quality Scanner",
            "status": "failed",
            "total_findings": 0,
            "findings": [],
            "error": "Ruff scan timed out."
        }

    except (json.JSONDecodeError, OSError) as error:
        return {
            "scanner": "Ruff Code Quality Scanner",
            "status": "failed",
            "total_findings": 0,
            "findings": [],
            "error": str(error)
        }
