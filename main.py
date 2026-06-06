import os
from dotenv import load_dotenv # type: ignore
from google import genai 
import argparse
from google.genai import types
from prompts import system_prompt
from call_functions import available_functions, call_function
import sys
def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    messages: list[types.Content] = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])] 
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("API_KEY is not found")
    client = genai.Client(api_key=api_key)
    for _ in range(20):
        response_1 = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(tools=[available_functions],system_instruction=system_prompt,temperature=0),)
        if not response_1.candidates is None:
            for candidate in response_1.candidates:
                messages.append(candidate.content)
            
        if response_1.usage_metadata is None:
            raise RuntimeError("received no metadata from the model")
        
        if not response_1.function_calls is None:
            function_results = []
            for function_call in response_1.function_calls:
                function_call_result = call_function(function_call)
                if not function_call_result.parts:
                    raise RuntimeError("function_call_result.parts is empty")
                
                # Validate that the first part has a function_response
                if function_call_result.parts[0].function_response is None:
                    raise RuntimeError("function_response is None")
                
                # Validate that the response field exists
                if function_call_result.parts[0].function_response.response is None:
                    raise RuntimeError("function_response.response is None")

                function_results.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=function_results))   
            continue
        if args.verbose:
            print(f"User prompt: {args.user_prompt}\nPrompt tokens: {response_1.usage_metadata.prompt_token_count}\nResponse tokens: {response_1.usage_metadata.candidates_token_count}")
        print(response_1.text)
        return
    print('the model could not execute the commands of the prompts within 20 iterations so no message was received')
    sys.exit(1)
    

if __name__ == "__main__":
    main()
