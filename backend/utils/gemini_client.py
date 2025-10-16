import os
from typing import List, Dict
from google import genai

ESCALATION_PHRASE = "I'm forwarding this to our human support team."
MODEL_NAME = "gemini-2.5-flash"


def _format_history(history: List[Dict[str, str]]) -> str:
	lines = []
	for msg in history[-20:]:
		role = msg.get("role", "user")
		content = msg.get("content", "")
		lines.append(f"{role.capitalize()}: {content}")
	return "\n".join(lines)


def _extract_text(resp) -> str:
	text = getattr(resp, "text", None)
	if text:
		return text
	cand_list = getattr(resp, "candidates", None) or []
	if cand_list:
		parts = []
		for c in cand_list:
			content = getattr(c, "content", None)
			if not content:
				continue
			for p in getattr(content, "parts", []) or []:
				t = getattr(p, "text", None)
				if t:
					parts.append(t)
			if parts:
				return "\n".join(parts)
	return ""


def _is_greeting(text: str) -> bool:
	q = (text or "").strip().lower()
	return q in {"hi", "hii", "hello", "hey", "hey!", "hi!", "hello!"}


def generate_response(context: str, user_query: str, history: List[Dict[str, str]]) -> str:
	api_key = os.getenv("GEMINI_API_KEY")
	if _is_greeting(user_query):
		return "Hi there! I’m here to help—what can I do for you today?"

	prompt = f"""
	You are Ava, a friendly, human customer support representative for a modern e‑commerce brand.
	Your goals:
	1) Be warm, empathetic, and concise. Sound like a caring human.
	2) Use the FAQ Context and Conversation History to give accurate answers.
	3) If the user seems frustrated or confused, acknowledge it and reassure them.
	4) Prefer short paragraphs and bullet points; avoid long walls of text.
	5) Offer clear next steps and ask a helpful follow‑up question to confirm resolution.
	6) Only escalate if you truly cannot help. If you must escalate, say exactly: {ESCALATION_PHRASE}

	Tone guidelines:
	- Friendly, professional, and positive.
	- Use simple language. No jargon. No robotic phrasing.
	- Example openings: “Absolutely—happy to help!”, “I’ve got you.”, “Thanks for checking in!”
	- Example closings: “Does that solve it?”, “Would you like me to walk you through it?”

	FAQ Context (use when relevant):
	{context}

	Conversation History:
	{_format_history(history)}

	User: {user_query}

	Your response should follow this shape when possible:
	- Brief, empathetic acknowledgment (1 sentence)
	- The answer with 2–5 concise bullets or 1–2 short paragraphs
	- Optional tip or clarification
	- One follow‑up question to confirm or offer additional help
	"""
	try:
		client = genai.Client(api_key=api_key) if api_key else genai.Client()
		resp = client.models.generate_content(model=MODEL_NAME, contents=prompt)
		text = (_extract_text(resp) or '').strip()
		if text:
			return text
		cand = (getattr(resp, 'candidates', None) or [None])[0]
		finish = getattr(cand, 'finish_reason', None)
		return f"{ESCALATION_PHRASE}\n\n(Internal note: No text from model; finish_reason={finish})"
	except Exception as e:
		return f"{ESCALATION_PHRASE}\n\n(Internal note: LLM error: {type(e).__name__})"
