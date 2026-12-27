
import re
from pathlib import Path

# Directories that should not be scanned
IGNORED_DIRS = {
    ".git",
    "node_modules",
    "venv",
    "__pycache__",
    ".venv",
    "dist",
    "build"
}

# File extensions to scan
SUPPORTED_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx",
    ".java", ".cpp", ".c", ".go",
    ".php", ".rb", ".json", ".yaml",
    ".yml", ".env", ".ini", ".cfg",
    ".properties", ".sql"
}

# Secret detection patterns
SECRET_PATTERNS = [
    {
        "name": "Hardcoded Password",
        "pattern": r"""(?i)\b(password|passwd|pwd)\b\s*[:=]\s*['"][^'"\s]{4,}['"]""",
        "severity": "HIGH",
        "recommendation": "Store passwords securely in environment variables or a secret manager."
    },
    {
        "name": "Hardcoded API Key",
        "pattern": r"""(?i)\b(api_key|apikey|api_secret)\b\s*[:=]\s*['"][^'"\s]{8,}['"]""",
        "severity": "HIGH",
        "recommendation": "Move API keys to environment variables."
    },
    {
        "name": "AWS Access Key",
        "pattern": r"\bAKIA[0-9A-Z]{16}\b",
        "severity": "CRITICAL",
        "recommendation": "Rotate exposed AWS credentials immediately."
    },
    {
        "name": "GitHub Token",
        "pattern": r"\bgh[pousr]_[A-Za-z0-9]{20,}\b",
        "severity": "CRITICAL",
        "recommendation": "Revoke the exposed GitHub token and generate a new one."
    },
    {
        "name": "Private Key",
        "pattern": r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
        "severity": "CRITICAL",
        "recommendation": "Remove private keys from the repository and rotate compromised credentials."
    },
    {
        "name": "Generic Secret",
        "pattern": r"""(?i)\b(secret_key|client_secret|access_token|auth_token)\b\s*[:=]\s*['"][^'"\s]{8,}['"]""",
        "severity": "HIGH",
        "recommendation": "Use a secure secret manager instead of hardcoding credentials."
    }
]


def scan_secrets(repository_path: str):

    root = Path(repository_path).resolve()

    if not root.exists() or not root.is_dir():
        raise ValueError("Repository directory does not exist")

    findings = []

    for file_path in root.rglob("*"):

        if not file_path.is_file():
            continue

        if any(part in IGNORED_DIRS for part in file_path.parts):
            continue

        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        if file_path.stat().st_size > 2 * 1024 * 1024:
            continue

        try:
            content = file_path.read_text(
                encoding="utf-8",
                errors="ignore"
            )

            for line_number, line in enumerate(
                content.splitlines(), start=1
            ):

                for rule in SECRET_PATTERNS:

                    if re.search(rule["pattern"], line):

                        # Never expose the actual credential
                        safe_snippet = re.sub(
                            r"""(['"])[^'"]{4,}(['"])""",
                            r"\1[REDACTED]\2",
                            line.strip()
                        )

                        findings.append({
                            "type": "Sensitive Information",
                            "issue": rule["name"],
                            "severity": rule["severity"],
                            "file": file_path.relative_to(root).as_posix(),
                            "line": line_number,
                            "code_snippet": safe_snippet[:300],
                            "recommendation": rule["recommendation"]
                        })

        except (OSError, UnicodeError):
            continue

    return {
        "scanner": "Secret Detection Scanner",
        "total_findings": len(findings),
        "findings": findings
    }
