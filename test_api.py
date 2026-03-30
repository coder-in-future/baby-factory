import anthropic
import os

client = anthropic.Anthropic(api_key="sk-ant-xxxxxx")  # paste your key here

message = client.messages.create(
    model="claude-opus-4-5",
    max_tokens=100,
    messages=[
        {"role": "user", "content": "Say hello!"}
    ]
)

print(message.content[0].text)
