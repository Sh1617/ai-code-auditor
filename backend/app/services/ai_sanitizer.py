
import re


REDACTION_PATTERNS = [
    # AWS access keys
    (
        r"\bAKIA[0-9A-Z]{16}\b",
        "[REDACTED_AWS_KEY]"
    ),

    # GitHub tokens
    (
        r"\bgh[pousr]_[A-Za-z0-9]{20,}\b",
        "[REDACTED_GITHUB_TOKEN]"
    ),

    # Private key headers
    (
        r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
        "[REDACTED_PRIVATE_KEY]"
    ),

    # Passwords and credentials in assignments
    (
        r"""(?i)\b(password|passwd|pwd|api_key|apikey|api_secret|secret_key|client_secret|access_token|auth_token)\b\s*[:=]\s*(['"])[^'"]{1,}(['"])""",
        r"\1=\2[REDACTED]\3"
    ),

    # Authorization bearer tokens
    (
        r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+",
        "Bearer [REDACTED]"
    ),

    # Generic long quoted values
    (
        r"""(['"])[^'"]{8,}(['"])""",
        r"\1[REDACTED]\2"
    )
]


def redact_sensitive_data(value):
    """Remove common credentials and secrets from text."""

    if not isinstance(value, str):
        return value

    sanitized = value

    for pattern, replacement in REDACTION_PATTERNS:
        sanitized = re.sub(
            pattern,
            replacement,
            sanitized
        )

    return sanitized


def prepare_findings_for_ai(findings):
    """
    Prepare scanner findings for Gemini.
    Excludes raw descriptions and recommendations because
    they may contain unredacted secrets.
    """

    safe_findings = []

    for finding in findings:

        safe_findings.append({
            "scanner": finding.get("scanner", "Unknown Scanner"),
            "type": redact_sensitive_data(
                finding.get("type", "")
            ),
            "issue": redact_sensitive_data(
                finding.get("issue", "")
            ),
            "severity": finding.get("severity", "LOW"),
            "confidence": finding.get("confidence", "UNKNOWN"),
            "file": finding.get("file", ""),
            "line": finding.get("line"),
            "code_snippet": redact_sensitive_data(
                finding.get("code_snippet", "")
            )
        })

    return safe_findings


def sanitize_ai_response(analysis):
    """
    Sanitize Gemini-generated analysis before returning it.
    """

    if not isinstance(analysis, list):
        raise ValueError("AI analysis must be a list.")

    safe_analysis = []

    for item in analysis:

        if not isinstance(item, dict):
            raise ValueError("Invalid AI analysis item.")

        safe_item = {}

        for key, value in item.items():

            if isinstance(value, str):
                safe_item[key] = redact_sensitive_data(value)
            else:
                safe_item[key] = value

        safe_analysis.append(safe_item)

    return safe_analysis
