from app.services.gemini_service import test_gemini_connection

if __name__ == "__main__":
    result = test_gemini_connection()
    print("Gemini Response:", result)