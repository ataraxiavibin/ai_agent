# main.py
#
from google import genai
from google.genai import types

import argparse
import os
import sys
from dotenv import load_dotenv

from call_function import available_functions, call_function

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("Gemini API key was not found in the .env file!")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    is_verbose = args.verbose

    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(tools=[available_functions],system_instruction=system_prompt)
        )

        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        if response.usage_metadata is None:
            raise RuntimeError("API request failed.")


        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        function_results = []
        if response.function_calls:
            for function_call in response.function_calls: # a list
                if function_call is None:
                    continue
                function_call_result = call_function(function_call, is_verbose)
                if not function_call_result.parts:
                    raise Exception("Function call result parts list is empty") # yo what?
                if function_call_result.parts[0].function_response is None:
                    raise Exception("No function call response (.function_response)")
                if function_call_result.parts[0].function_response.response is None:
                    raise Exception(f"No function call response")

                function_results.append(function_call_result.parts[0])
                if is_verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
        else:
            print(response.text)
            return 0

        messages.append(types.Content(role="user", parts=function_results))

    sys.exit(1)

if __name__ == "__main__":
    main()
