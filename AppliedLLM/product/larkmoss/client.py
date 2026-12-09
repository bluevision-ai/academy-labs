"""The one function that talks to the model provider.

Swapping providers means rewriting this function and nothing else in the product.
"""
from openai import OpenAI

client = OpenAI()   # reads OPENAI_API_KEY from the environment


def reply(system_prompt, ticket, model, temperature=None):
    request = {"model": model, "messages": [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": ticket}]}
    if temperature is not None:   # some models have none
        request["temperature"] = temperature
    response = client.chat.completions.create(**request)
    return response.choices[0].message.content
