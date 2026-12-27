import json

from app.services.ai_analyzer import parse_gemini_response
from app.services.ai_analyzer import validate_analysis, REQUIRED_FIELDS

# Test 1: Normal JSON
normal_json = json.dumps([
    {"issue": "Test"}
])

result1 = parse_gemini_response(normal_json)

print("Test 1:", result1)


# Test 2: JSON inside Markdown code fences
markdown_json = '''```json
[
    {"issue": "Test"}
]
```'''

result2 = parse_gemini_response(markdown_json)

print("Test 2:", result2)


# Test 3: Empty response should be rejected
try:
    parse_gemini_response("")
    print("Test 3: FAILED")

except ValueError:
    print("Test 3: PASSED")


print("\nAll response parser tests completed!")


valid_item = {
    field: "Test value"
    for field in REQUIRED_FIELDS
}

valid_item["severity"] = "MEDIUM"
valid_item["confidence"] = "HIGH"

# Add an unexpected field
valid_item["extra_field"] = "Unexpected data"

try:
    validate_analysis([valid_item], 1)
    print("Test 4: FAILED")

except ValueError:
    print("Test 4: PASSED")


# Test 5: Reject missing required fields
invalid_item = {
    "issue": "Test issue",
    "severity": "MEDIUM"
}

try:
    validate_analysis([invalid_item], 1)
    print("Test 5: FAILED")

except ValueError:
    print("Test 5: PASSED")