from google import genai

client = genai.Client(api_key="Paste your own gemini api key")

response = client.models.generate_content(
    model="models/gemini-2.5-flash",
    contents="Say hello from Gemini 2.5!"
)

print(response.text)



