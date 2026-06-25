from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from openai import OpenAI
import json
import re
import tiktoken

# Initialize core FastAPI backend framework
app = FastAPI(title="Enterprise Support API Engine")

# Instantiate client abstraction targeting local host engine endpoints
client = OpenAI(
    base_url="http://host.docker.internal:11434/v1",
    api_key="sk-no-key"
)

# Enforce strict input validation boundaries using Pydantic Schemas
class TicketRequest(BaseModel):
    ticket_text: str
    model: str
    temperature: float
    prompt_type: str

# Fixed cloud-compute equivalent pricing scale per 1M production tokens
PRICING_PER_MILLION_TOKENS = {
    "llama3": {"input": 0.15, "output": 0.60},
    "llama3.2": {"input": 0.15, "output": 0.60},
    "mistral": {"input": 0.15, "output": 0.60}
}

def count_tokens(text: str) -> int:
    """Calculates granular token volume leveraging the standard tiktoken base encoding."""
    encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(text))

@app.post("/classify")
async def classify_ticket(request: TicketRequest):
    
    # --- 1. TELEMETRY: CAPTURE INITIAL STATE ---
    original_tokens = count_tokens(request.ticket_text)

    # --- 2. OPTIMIZATION: CONTEXT TRIMMING VIA REGEX ---
    # Employs strict word boundaries (\b) to isolate and eliminate empty pleasantries
    noise_pattern = re.compile(r"\b(hello|hi|hey|thanks|thank you|regards|please help)\b", re.IGNORECASE)
    cleaned_text = noise_pattern.sub("", request.ticket_text).strip()

    # --- 3. TELEMETRY: COMPUTE OPTIMIZATION METRICS ---
    trimmed_tokens = count_tokens(cleaned_text)
    tokens_saved = original_tokens - trimmed_tokens
    percent_saved = round((tokens_saved / original_tokens * 100), 1) if original_tokens > 0 else 0

    # --- 4. PROMPT ENGINEERING PATTERNS ---
    if request.prompt_type == "Zero-Shot":
        system_prompt = "Classify this ticket into [Bug, Feature Request, Billing, Other]. Return strictly a JSON with keys: 'category' and 'reason'."
        
    elif request.prompt_type == "Few-Shot":
        system_prompt = """Classify this ticket into [Bug, Feature Request, Billing, Other]. Return strictly a JSON with keys: 'category' and 'reason'.
        Example 1: 'App crashes on launch' -> {"category": "Bug", "reason": "Crash issue"}
        Example 2: 'Charged twice' -> {"category": "Billing", "reason": "Payment issue"}
        Example 3: 'Need dark mode' -> {"category": "Feature Request", "reason": "UI enhancement"}
        """
        
    else:
        # Chain-of-Thought (CoT) Engineering Pattern
        system_prompt = "Classify this ticket into [Bug, Feature Request, Billing, Other]. Think step-by-step. Return strictly a JSON with keys: 'reasoning_steps' (explain logic), and 'category'."

    # --- 5. COMPUTE INTERACTION PIPELINE ---
    try:
        response = client.chat.completions.create(
            model=request.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": cleaned_text}
            ],
            temperature=request.temperature,
            response_format={"type": "json_object"}
        )
        
        # Isolate conversational data outputs
        raw_result = response.choices[0].message.content
        parsed_json = json.loads(raw_result)
        
        # --- 6. TOKEN ACCOUNTING & OLLAMA METADATA FALLBACK ---
        usage = response.usage
        input_tokens = usage.prompt_tokens if usage and getattr(usage, 'prompt_tokens', None) else count_tokens(system_prompt + cleaned_text)
        output_tokens = usage.completion_tokens if usage and getattr(usage, 'completion_tokens', None) else count_tokens(raw_result)
        
        # --- 7. APPLIED FINANCIAL ANALYTICS ---
        pricing = PRICING_PER_MILLION_TOKENS.get(request.model, {"input": 0.15, "output": 0.60})
        cost_estimate_usd = (input_tokens * pricing["input"] / 1_000_000) + (output_tokens * pricing["output"] / 1_000_000)
        
        # --- 8. CONSTRUCT STANDARDIZED API INTERCHANGE PAYLOAD ---
        return {
            "status": "success", 
            "data": parsed_json,
            "tokens": {
                "input": input_tokens,
                "output": output_tokens,
                "total": input_tokens + output_tokens
            },
            "context_trimming": {
                "original_tokens": original_tokens,
                "trimmed_tokens": trimmed_tokens,
                "tokens_saved": tokens_saved,
                "percent_saved": percent_saved
            },
            "cost_estimate_usd": cost_estimate_usd
        }
        
    except Exception as e:
        # Enforce execution safety limits to preserve server uptime
        raise HTTPException(status_code=500, detail=str(e))