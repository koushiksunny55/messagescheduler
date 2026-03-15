from google import genai

client = genai.Client(api_key="AIzaSyDdxsgmp2InONx7orUeKmOid1lqP5vpUdE")

response = client.models.generate_content(
    model="models/gemini-2.5-flash",
    contents="Say hello from Gemini 2.5!"
)

print(response.text)



# from google import genai

# client = genai.Client(api_key="AIzaSyDdxsgmp2InONx7orUeKmOid1lqP5vpUdE")

# for model in client.models.list():
#     print(model.name)
