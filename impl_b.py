"""B. Custom agent: our own small loop, the model calls http_post itself."""
import json

import anthropic

from common import CATEGORY_RULES, ENDPOINTS, MODEL, PROXY, http_post

client = anthropic.Anthropic(base_url=PROXY, api_key="local")

SYSTEM = f"""Sen bir müşteri şikayeti yönlendirme agent'ısın. Şikayeti oku, kategorisini belirle ve
http_post aracıyla ilgili birimin adresine gönder. Gövde: {{"metin": <şikayet>, "kategori": <kategori>}}.
Gönderdikten sonra tek satırla bitir.
{CATEGORY_RULES}
Birim adresleri:
""" + "\n".join(f"- {k}: {v}" for k, v in ENDPOINTS.items())

TOOLS = [{
    "name": "http_post",
    "description": "Bir URL'ye JSON gövdeyle POST isteği atar.",
    "input_schema": {"type": "object", "properties": {"url": {"type": "string"}, "body": {"type": "object"}},
                     "required": ["url", "body"]},
}]


def run(text, max_turns=6):
    messages = [{"role": "user", "content": f"Müşteri şikayeti:\n{text}"}]
    posted = []
    for _ in range(max_turns):
        r = client.messages.create(model=MODEL, max_tokens=400, system=SYSTEM, tools=TOOLS, messages=messages)
        messages.append({"role": "assistant", "content": [b.model_dump(exclude_none=True) for b in r.content]})
        calls = [b for b in r.content if b.type == "tool_use"]
        if not calls:
            break
        results = []
        for c in calls:
            status, body = http_post(c.input.get("url", ""), c.input.get("body", {}))
            posted.append(c.input.get("url", ""))
            results.append({"type": "tool_result", "tool_use_id": c.id, "content": json.dumps({"status": status, "body": body})})
        messages.append({"role": "user", "content": results})
    category = posted[-1].rsplit("/", 1)[-1] if posted else None
    return {"category": category, "posted": bool(posted)}
