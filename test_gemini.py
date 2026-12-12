
from dotenv import load_dotenv
from google import genai
import os

load_dotenv(dotenv_path=".env", override=True)

api_key = os.getenv("GEMINI_API_KEY")

print("API key found:", bool(api_key))

if api_key:
    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Say hello"
    )

    print(response.text)
