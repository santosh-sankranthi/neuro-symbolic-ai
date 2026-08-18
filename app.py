import os
from dotenv import load_dotenv
from openai import OpenAI

# 1. Load environment variables
load_dotenv()

opencode_key = os.getenv("OPENCODE_API_KEY")
if not opencode_key:
    raise ValueError("OPENCODE_API_KEY not found in .env file.")

# 2. Initialize the OpenAI client pointing to the OpenCode Go endpoint
client = OpenAI(
    api_key=opencode_key,
    base_url="https://opencode.ai/zen/go/v1"  # OpenCode Go's OpenAI-compatible URL
)

def run_opencode_test():
    print("Sending request to OpenCode Go endpoint...")
    
    # 3. Call the OpenCode Go model (using a Go catalog model like kimi-k3 or deepseek-v4-pro)
    response = client.chat.completions.create(
        model="kimi-k3",  # Or another model you have access to in the Go catalog
        messages=[
            {"role": "system", "content": "You are a helpful coding assistant."},
            {"role": "user", "content": "Write a short Python function to calculate the Fibonacci sequence."}
        ]
    )
    
    print("\n=== OPENCODE GO RESPONSE ===")
    print(response.choices[0].message.content)

if __name__ == "__main__":
    run_opencode_test()