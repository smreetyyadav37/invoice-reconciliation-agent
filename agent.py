import os
import json
from dotenv import load_dotenv
from groq import Groq

# Load environment variables from the .env file
load_dotenv()
client = Groq()

# Mock Backend Function
# In a real app, these would hit an actual database or CRM system.
def get_invoice_details(invoice_id: str) -> dict | str:
    if invoice_id == "INV-999":
        return "ERROR 502: BILLING DATABASE TIMEOUT"
    
    return {
        "invoice_id": "INV-100", 
        "total_billed": 500, 
        "line_items": ["Platform Fee: $300", "Overage: $200"]
    }

def get_client_contract(client_email: str) -> dict:
    return {
        "client_email": "hello@acmecorp.com", 
        "plan_type": "Pro",
        "monthly_platform_fee": 300, 
        "overage_status": "Waived"
    }

# This is how we explain our Python functions to the LLM so it knows when and how to use them.
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_invoice_details",
            "description": "Fetch invoice details like total billed and line items using the invoice ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "invoice_id": {"type": "string", "description": "The invoice ID, e.g., INV-100"}
                },
                "required": ["invoice_id"],
            },
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_client_contract",
            "description": "Fetch client contract details and plan type using their email.",
            "parameters": {
                "type": "object",
                "properties": {
                    "client_email": {"type": "string", "description": "The client's email address."}
                },
                "required": ["client_email"],
            },
        }
    }
]

# The brain of the agent. I added a strict instruction at the top to stop it from writing out the function in text.
SYSTEM_PROMPT = """
You are a helpful finance assistant for Acme Corp. You MUST use the provided tools to fetch data before answering. Do not attempt to guess or output raw function code.

Steps to follow:
1. Find the invoice ID and email in the user's message.
2. Use get_invoice_details to see what we charged them.
3. Use get_client_contract to check their actual plan details.
4. Compare the bill to their plan (e.g., check if they should be paying for overages).
5. Draft a polite email explaining the situation. If we made a mistake, admit it and say we'll send a fixed invoice.

IMPORTANT: If you call get_invoice_details and get an "ERROR 502" timeout, stop right there. Don't guess the info. Just draft a quick email apologizing for the delay, say our billing system is down, and tell them we'll check on it later.
"""

def main():
    print("Spinning up the agent...\n")

    user_email_prompt = "Hi, I am Daniel from Acme Corp. Why is invoice INV-100 for $500? We have overages waived on our Pro plan. My email is hello@acmecorp.com"
    
    # This keeps track of the conversation history
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_email_prompt}
    ]

    # A dictionary to log our execution trace for the assignment deliverables
    trace_log = {
        "initial_prompt": user_email_prompt,
        "tool_calls_made": [],
        "final_output": "",
        "total_tokens": 0
    }

    # Main agent loop: Keep talking to the LLM until it gives us a final text answer
    while True:
        # I added temperature=0 to make the model completely deterministic and prevent formatting glitches
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile", 
            messages=messages,
            tools=tools,
            tool_choice="auto",
            temperature=0  
        )

        msg = response.choices[0].message
        
        # It tracks token usage if the API provides it
        if response.usage:
            trace_log["total_tokens"] += response.usage.total_tokens
        
        messages.append(msg.model_dump(exclude_none=True))

        # Check if the LLM decided it needs to fetch data using a tool
        if msg.tool_calls:
            print("Agent is calling tools...")
            
            for tool_call in msg.tool_calls:
                func_name = tool_call.function.name
                args = json.loads(tool_call.function.arguments)
                
                print(f" -> Running {func_name} with {args}")
                
                # Execute the actual python function based on what the LLM asked for
                if func_name == "get_invoice_details":
                    result = get_invoice_details(invoice_id=args.get("invoice_id"))
                elif func_name == "get_client_contract":
                    result = get_client_contract(client_email=args.get("client_email"))
                else:
                    result = f"Error: Unknown tool {func_name}"

                # Log it for our trace file
                trace_log["tool_calls_made"].append({
                    "function": func_name,
                    "arguments": args,
                    "output": result
                })

                # Feed the tool's result back into the chat history for the LLM to read
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": func_name,
                    "content": json.dumps(result)
                })
            
            continue 
        
        # If no tools were called, the LLM has finished drafting the email
        else:
            final_email = msg.content
            print("\nDone! Here is the drafted email:")
            print("-" * 40)
            print(final_email)
            print("-" * 40)
            
            trace_log["final_output"] = final_email
            break 

    # Save our deliverables to the local folder
    with open("execution_trace.json", "w") as f:
        json.dump(trace_log, f, indent=4)
        
    with open("raw_message_history.json", "w") as f:
        json.dump(messages, f, indent=4)
        
    print("\nSaved trace logs to JSON files.")

if __name__ == "__main__":
    main()