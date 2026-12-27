
from app.services.ai_analyzer import analyze_findings


test_findings = [
    {
        "scanner": "Bandit",
        "issue": "Hardcoded password",
        "severity": "HIGH",
        "confidence": "HIGH",
        "file": "database.py",
        "line": 5,
        "code_snippet": 'password = "[REDACTED]"'
    },
    {
        "scanner": "Ruff",
        "issue": "Unused import",
        "severity": "MEDIUM",
        "file": "main.py",
        "line": 2,
        "code_snippet": "import os"
    }
]


if __name__ == "__main__":

    print("Sending test findings to Gemini...")

    results = analyze_findings(test_findings)

    print("\nGemini AI Analysis:")

    for index, result in enumerate(results, start=1):
        print(f"\nFinding {index}")
        print("Issue:", result.get("issue"))
        print("Severity:", result.get("severity"))
        print("Explanation:", result.get("explanation"))
        print("Impact:", result.get("impact"))
        print("Suggested Fix:", result.get("suggested_fix"))
        print("Code Example:", result.get("code_example"))
        print("Confidence:", result.get("confidence"))

    print("\nGemini AI analysis test completed!")
