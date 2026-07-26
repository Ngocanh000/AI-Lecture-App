from dotenv import load_dotenv
load_dotenv()

import os, json, re
from groq import AsyncGroq

client = AsyncGroq(api_key=os.getenv("GROQ_API_KEY"))

SYS = """Ban la tro giang hoc thuat. Tu transcript bai giang,
tao tai lieu on tap. Chi tra ve JSON thuan, bat dau bang { va ket thuc bang }.
Khong them bat ky chu nao ngoai JSON.
{
  "executive_summary": "Tom tat 150 tu, 1 doan van",
  "key_concepts": [{"term": "...", "definition": "..."}],
  "structured_notes": [{"heading": "...", "content": "..."}],
  "action_items": ["Bai tap...", "Doc them..."]
}"""

async def summarize_text(transcript):
    r = await client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYS},
            {"role": "user",   "content": "Transcript:\n\n" + transcript[:8000]}
        ],
        max_tokens=2000,
        temperature=0.3
    )
    raw = r.choices[0].message.content.strip()
    # Tim JSON trong response
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        return json.loads(match.group())
    raise ValueError("Khong tim thay JSON trong response: " + raw[:200])