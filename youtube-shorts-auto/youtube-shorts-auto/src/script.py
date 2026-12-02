"""Hindi motivational script generator (template-based, no LLM key needed).

Optional: set OPENAI_API_KEY env var to use GPT for richer scripts.
Otherwise picks a random template + fills in today's topic.
"""
import random
import os

# 7 different narrative templates — short (under 60s when read out loud)
TEMPLATES = [
    {
        "title": "{kw} — ek sachi kahani jo aapko hil degi",
        "lines": [
            "Kya aapne kabhi socha hai ki {kw} aapki zindagi kaise badal sakti hai?",
            "Ek aadmi tha. Sab keh rahe the, ab kuch nahi hoga.",
            "Par usne {kw} ko apni taqat banaya, kamzori nahi.",
            "Aaj log use example dete hain.",
            "Kyunki usne nahi seekha haar manna.",
            "Aap bhi uske jaise khade raho.",
            "Manzil zarur milegi. Subscribe zarur karein.",
        ],
    },
    {
        "title": "{kw}: 5 second me aapko ek bada lesson",
        "lines": [
            "Ek bada lesson, sirf paanch second me.",
            "{kw} — aisi cheez jo aapko aksar dard deti hai.",
            "Par usi dard me aapki taqat chhipi hai.",
            "Bina dukh ke, sukh ka kya mol?",
            "Bina girne ke, khade hone ka kya matlab?",
            "Aaj se ek vada karo — haar nahi manunga.",
            "Like karo, aur milte hain kal phir.",
        ],
    },
    {
        "title": "{kw} ne seekha diya ye baat...",
        "lines": [
            "{kw} — ye lafz sunte hi ek yaad aati hai.",
            "Ek chota baccha gir gir ke chalna seekhata hai.",
            "Girna nahi, uthna zaroori hai.",
            "Aap kya kar rahe hain apni zindagi me?",
            "Khud se poocho. Jawab aapko milega.",
            "Ye zindagi hai. Jeeto, haar na mano.",
            "Subscribe karein, roz aisi kahaniyaan.",
        ],
    },
    {
        "title": "Aaj ki kahani: {kw}",
        "lines": [
            "Aaj ki kahani, aaj ka lesson.",
            "{kw} — ye aisa lafz hai jo sabko disturb karta hai.",
            "Par samjhdar log usme opportunity dekhte hain.",
            "Ek ped jab thand me pat jhadta hai, to soorta nahi.",
            "Phir spring aata hai, phir patte aate hain.",
            "Aap bhi waisa ped ho. Sabr rakho.",
            "Like aur share, agar ye baat lagi.",
        ],
    },
    {
        "title": "Ye {kw} ke baare me 99% log nahi jaante",
        "lines": [
            "Ek raaz jo aksar log nahi jaante.",
            "{kw} ke peeche ek purani kahani hai.",
            "Jo log is par dhyaan dete hain, wo jeet jaate hain.",
            "Jo ignore karte hain, wo pichhe reh jaate hain.",
            "Aap kaun? Aap kaun banna chahte hain?",
            "Faisla ab karo. Kal nahi.",
            "Subscribe karein, aur sikhte raho.",
        ],
    },
    {
        "title": "{kw} — apne aap par vishwas ka safar",
        "lines": [
            "Ek safar — apne aap par vishwas ka.",
            "{kw} ka matlab badal jaata hai jab aap strong ho jaate ho.",
            "Pehle din darr lagta tha.",
            "Aaj usi cheez ne aapko banaya hai.",
            "Har musibat ek teacher hai.",
            "Har dard ek teacher hai.",
            "Aap student ho. Seekhte raho. Subscribe karein.",
        ],
    },
    {
        "title": "{kw} ka asli matlab — soch ko badlo",
        "lines": [
            "Soch badlo, zindagi badal jaayegi.",
            "{kw} ka asli matlab samajhna zaroori hai.",
            "Wo sirf shabd nahi, ek signal hai.",
            "Aapko bata raha hai — ab utho, ab khade ho.",
            "Waqt nikal raha hai. Aap so rahe ho?",
            "Chalo, ab ek kadam aage.",
            "Aap kar sakte ho. Like + subscribe.",
        ],
    },
]


def build_script(topic: str, llm_key: str = None) -> dict:
    """Build a Hindi script dict with {title, body, lines} for the given topic."""
    if llm_key or os.environ.get("OPENAI_API_KEY"):
        try:
            return _build_with_llm(topic, llm_key or os.environ.get("OPENAI_API_KEY"))
        except Exception as e:
            print(f"[script] LLM failed, using template: {e}")

    tpl = random.choice(TEMPLATES)
    title = tpl["title"].format(kw=topic)
    lines = [ln.format(kw=topic) for ln in tpl["lines"]]
    body = " ".join(lines)
    return {"title": title, "lines": lines, "body": body}


def _build_with_llm(topic: str, api_key: str) -> dict:
    """Optional: use OpenAI to generate richer Hindi script. Requires openai package."""
    import openai
    client = openai.OpenAI(api_key=api_key)
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You write short Hindi motivational shorts scripts (under 50 seconds when read aloud)."},
            {"role": "user", "content": f"Topic: {topic}. Write a Hindi motivational short script — 7 short lines, ending with a subscribe CTA. Return as JSON: {{\"title\": \"...\", \"lines\": [\"line1\", ...]}}."},
        ],
        response_format={"type": "json_object"},
        temperature=0.9,
    )
    import json
    data = json.loads(resp.choices[0].message.content)
    return {"title": data["title"], "lines": data["lines"], "body": " ".join(data["lines"])}


if __name__ == "__main__":
    s = build_script("Mehnat")
    print("Title:", s["title"])
    print("Body:", s["body"])
    print(f"Lines: {len(s['lines'])}")
