
from unittest.mock import patch, MagicMock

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
    }
]


def create_valid_response():
    response = MagicMock()
    response.text = """
    [
        {
            "issue": "Hardcoded password",
            "severity": "HIGH",
            "explanation": "A password is hardcoded in the source code.",
            "impact": "Unauthorized access.",
            "suggested_fix": "Use environment variables.",
            "code_example": "password = os.environ.get('DB_PASSWORD')",
            "confidence": "HIGH"
        }
    ]
    """
    return response


def test_retry_after_invalid_response():

    with patch(
        "app.services.ai_analyzer.client.models.generate_content"
    ) as mock_generate:

        mock_generate.side_effect = [
            MagicMock(text="Invalid JSON"),
            create_valid_response()
        ]

        results = analyze_findings(test_findings)

        assert len(results) == 1
        assert results[0]["severity"] == "HIGH"
        assert mock_generate.call_count == 2

        print("PASS: Analyzer recovered after an invalid response.")


def test_stop_after_three_failed_attempts():

    with patch(
        "app.services.ai_analyzer.client.models.generate_content"
    ) as mock_generate:

        mock_generate.side_effect = Exception("Temporary API error")

        try:
            analyze_findings(test_findings)
            raise AssertionError("Expected RuntimeError was not raised.")

        except RuntimeError as error:
            assert "3 attempts" in str(error)
            assert mock_generate.call_count == 3

            print("PASS: Analyzer stopped after 3 failed attempts.")


if __name__ == "__main__":

    test_retry_after_invalid_response()
    test_stop_after_three_failed_attempts()

    print("\nAll retry tests passed!")

