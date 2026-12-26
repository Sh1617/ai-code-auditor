
from app.services.ai_sanitizer import (
    redact_sensitive_data,
    prepare_findings_for_ai,
    sanitize_ai_response
)


# Test 1: Password redaction
password = 'password = "my_secret_password_123"'
safe_password = redact_sensitive_data(password)

print("Password:", safe_password)

assert "my_secret_password_123" not in safe_password
assert "[REDACTED]" in safe_password


# Test 2: AWS key redaction
aws_key = "AKIA1234567890ABCDEF"
safe_aws = redact_sensitive_data(aws_key)

print("AWS:", safe_aws)

assert "AKIA1234567890ABCDEF" not in safe_aws
assert "[REDACTED_AWS_KEY]" in safe_aws


# Test 3: GitHub token redaction
github_token = "ghp_ABCDEFGHIJKLMNOPQRSTUVWXYZ123456"
safe_github = redact_sensitive_data(github_token)

print("GitHub:", safe_github)

assert github_token not in safe_github
assert "[REDACTED_GITHUB_TOKEN]" in safe_github


# Test 4: Environment variable name preservation
safe_code = "password = os.environ.get('DB_PASSWORD')"
redacted_code = redact_sensitive_data(safe_code)

print("Safe code:", redacted_code)

assert "DB_PASSWORD" in redacted_code


# Test 5: Bandit finding sanitization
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

assert "postgres123" not in str(safe_findings)
assert "[REDACTED]" in str(safe_findings)


# Test 6: Gemini response sanitization
ai_response = [
    {
        "issue": "Hardcoded password",
        "severity": "HIGH",
        "explanation": 'password = "secret123456"',
        "impact": "Unauthorized database access",
        "suggested_fix": "Use environment variables.",
        "code_example": "password = os.environ.get('DB_PASSWORD')",
        "confidence": "HIGH"
    }
]

safe_response = sanitize_ai_response(ai_response)

print("\nSanitized AI response:")
print(safe_response)

assert "secret123456" not in str(safe_response)
assert "DB_PASSWORD" in str(safe_response)


# Test 7: Invalid AI response
try:
    sanitize_ai_response("invalid response")
    raise AssertionError("Invalid AI response was accepted.")
except ValueError:
    print("\nInvalid AI response correctly rejected.")


print("\nAll sanitizer tests passed!")


from app.services.ai_sanitizer import redact_sensitive_data

test_value = 'POSTGRES_PASSWORD = "mysecret123"'

print("\nPostgreSQL password test:")
print(redact_sensitive_data(test_value))