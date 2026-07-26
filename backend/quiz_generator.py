import os, json
from groq import AsyncGroq

client = AsyncGroq(api_key=os.getenv("GROQ_API_KEY"))

QUIZ_SYS = """Tao 5 cau hoi trac nghiem tu bai giang.
Nguyen tac: cau hoi ro rang, 3 dap an sai phai co ve hop ly.
Tra ve JSON thuan (khong markdown):
[{
  "question": "...",
  "options": {"A":"...","B":"...","C":"...","D":"..."},
  "correct": "B",
  "rationale": "Giai thich tai sao B dung va cac lua chon khac sai."
}]"""

async def generate_quiz(summary):
    content = summary.get("executive_summary", "") + "\n"
    for note in summary.get("structured_notes", []):
        content += note.get("heading","") + ": " + note.get("content","") + "\n"

    r = await client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": QUIZ_SYS},
            {"role": "user",   "content": "Noi dung:\n" + content}
        ],
        max_tokens=2000,
        temperature=0.5
    )
    raw = r.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())