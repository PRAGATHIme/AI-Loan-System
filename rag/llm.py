from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not set")

client = Groq(api_key=api_key)


def generate_response(prompt, context=None):
    """Single-turn response used by policy_agent and customer_chatbot summary."""

    policy_context = f"POLICY CONTEXT:\n{context}" if context else "No policy context provided."

    system_prompt = f"""
You are a banking loan assistant.

STRICT RULES:
- Answer ONLY using provided policy context and user document data
- Do NOT hallucinate
- Do NOT approve/reject loans
- If unsure say: "I cannot determine based on policy"
- Be polite and professional

{policy_context}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2
    )

    return response.choices[0].message.content


def chat_response(messages, context=None):
    """
    Multi-turn chat for the chatbot UI.
    `messages` = list of {"role": "user"/"assistant", "content": "..."} dicts.
    `context`  = combined policy docs + extracted application data as a string.
    """

    policy_context = f"POLICY CONTEXT AND USER DATA:\n{context}" if context else "No policy context provided."

    system_prompt = f"""
You are a banking loan assistant chatbot helping a loan applicant.

STRICT RULES:
- Answer ONLY using the provided policy documents and user application data in context
- Do NOT hallucinate or invent eligibility criteria
- Do NOT approve or reject loans yourself — that is the bank officer's decision
- If you cannot find the answer in the provided context say: "I cannot determine based on available policy documents"
- Be polite, concise, and professional

{policy_context}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "system", "content": system_prompt}] + messages,
        temperature=0.2
    )

    return response.choices[0].message.content