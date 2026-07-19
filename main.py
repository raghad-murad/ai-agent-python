import os
import sys
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function

# Entry point for the AI agent chatbot. It takes a user prompt, sends it to the model, and handles function calls and responses

# The agent will continue to generate content and call functions until it receives a final response or reaches the maximum number of iterations
MAX_ITERATIONS = 20
MODEL = "gemini-flash-latest"

# Function to generate content from the model, handling function calls and appending results to the messages list
def generate_content(client, messages, verbose):

    # Generate content from the model, passing in the available functions and system prompt
    response = client.models.generate_content(
        model=MODEL,
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt,
        ),
    )

    # If verbose, print the prompt and response token counts for debugging
    if verbose and response.usage_metadata is not None:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)

    if response.function_calls:
        for function_call_part in response.function_calls:
            result_content = call_function(function_call_part, verbose)
            function_response = result_content.parts[0].function_response
            if not function_response or not function_response.response:
                raise RuntimeError(f"Function {function_call_part.name} returned no content")
            if verbose:
                print(f"-> {function_response.response}")
            messages.append(result_content)
        return None 

    return response.text 


def main():

    # Parse command-line arguments for the user prompt and verbosity
    parser = argparse.ArgumentParser(description="AI Agent Chatbot")
    parser.add_argument("user_prompt", type=str, help="The prompt to send to the model")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    # Load the API key from the .env file and initialize the GenAI client
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("GEMINI_API_KEY not found. Did you add it to your .env file?")

    client = genai.Client(api_key=api_key)

    # Initialize the messages list with the user prompt, and start the content generation loop
    messages = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)]),
    ]

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")

    # Loop to generate content and handle function calls until a final response is received or the maximum number of iterations is reached
    for _ in range(MAX_ITERATIONS):
        final_response = generate_content(client, messages, args.verbose)
        if final_response is not None:
            print("Final response:")
            print(final_response)
            return

    print(f"Error: Agent reached maximum iterations ({MAX_ITERATIONS}) without a final response")
    sys.exit(1)


if __name__ == "__main__":
    main()