
from app.services.ai_sanitizer import (
    redact_sensitive_data,
    prepare_findings_for_ai
)


# Test 1: Password
password = 'password = "my_secret_password_123"'
print("Password:", redact_sensitive_data(password))

# Test 2: AWS key
aws_key = "AKIA1234567890ABCDEF"
print("AWS:", redact_sensitive_data(aws_key))

# Test 3: GitHub token
github_token = "ghp_ABCDEFGHIJKLMNOPQRSTUVWXYZ123456"
print("GitHub:", redact_sensitive_data(github_token))

# Test 4: Bandit finding with sensitive description
findings = [
    {
        "scanner": "Bandit",
        "issue": "Hardcoded password",
        "severity": "HIGH",
        "confidence": "HIGH",
        "file": "database.py",
        "line": 5,
        "code_snippet": 'password = "postgres123"',
        "description": "Possible hardcoded password: postgres123",
        "recommendation": "Use environment variables."
    }
]

safe_findings = prepare_findings_for_ai(findings)

print("\nSafe findings:")
print(safe_findings)

# Verify no original password is present
assert "postgres123" not in str(safe_findings)
assert "[REDACTED]" in str(safe_findings)

print("\nAll sanitizer tests passed!")
