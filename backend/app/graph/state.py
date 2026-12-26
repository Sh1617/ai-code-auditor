from typing import Any, TypedDict


class CodeAuditState(TypedDict):
    """Shared state for the AI Code Auditor workflow."""

    repository_path: str

    scanner_results: dict[str, Any]

    findings: list[dict[str, Any]]

    security_analysis: list[dict[str, Any]]

    bug_analysis: list[dict[str, Any]]

    quality_analysis: list[dict[str, Any]]

    verification_results: list[dict[str, Any]]

    errors: list[str]