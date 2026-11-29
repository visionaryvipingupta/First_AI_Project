import os
from google import genai
from google.genai import types
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# apikey=os.getenv("GEMINI_API_KEY1")
# #print(api_key)
# client=genai.Client()
# resource = client.models.generate_content(
#     model= "gemini-3.5-flash-preview",
#     contents="who are you", #"brief explain about eventual consistency vs strong consistency",
#     config=types.GenerateContentConfig(
#         temperature=0.2,
#         response_mime_type="application/json",
#         max_output_tokens=500,
#     ),
# )
# print(resource.text)
# print(resource.usage_metadata)

#apikey=os.getenv("GROQ_API_KEY")
#client = OpenAI(api_key=apikey)  # Automatically reads OPENAI_API_KEY

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)
response = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {"role": "user", "content": "What is Python?"}
    ],
    max_tokens=500
)

print(response.choices[0].message.content)
print(response.usage.prompt_tokens)         # Tokens in your request
print(response.usage.completion_tokens)     # Tokens in response
print(response.usage.total_tokens)   