import os
import time
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import ClientError
from prompts import system_prompt
from call_function import available_functions, call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if api_key is None:
    raise RuntimeError("GEMINI_API_KEY not found in environment variables")
client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="AI Agent")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

if args.verbose:
    print(f"User prompt: {args.user_prompt}")

messages: list[types.Content] = [
    types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
]

def generate_with_retry(client, messages, config):
    for attempt in range(5):
        try:
            return client.models.generate_content(
                model="gemini-2.5-flash",
                contents=messages,
                config=config,
            )
        except ClientError as e:
            if "429" in str(e) and attempt < 4:
                wait = 15 * (attempt + 1)
                print(f"Rate limited, waiting {wait}s...")
                time.sleep(wait)
            else:
                raise

config = types.GenerateContentConfig(
    tools=[available_functions],
    system_instruction=system_prompt,
    temperature=0
)

for _ in range(20):
    response = generate_with_retry(client, messages, config)

    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)

    if not response.function_calls:
        print(f"Final response:\n{response.text or str(response)}")
        break

    function_responses = []
    for function_call in response.function_calls:
        result = call_function(function_call, verbose=args.verbose)

        if not result.parts:
            raise Exception("No parts in function call result")
        if result.parts[0].function_response is None:
            raise Exception("No function response")
        if result.parts[0].function_response.response is None:
            raise Exception("No response in function response")

        function_responses.append(result.parts[0])

        if args.verbose:
            print(f"-> {result.parts[0].function_response.response}")

    messages.append(types.Content(role="user", parts=function_responses))

else:
    print("Error: Maximum iterations reached without a final response")
    exit(1)
