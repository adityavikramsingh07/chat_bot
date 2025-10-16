from typing import List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import or_
from ..models import FAQ


def _score(text: str, terms: List[str]) -> int:
	text_l = text.lower()
	return sum(text_l.count(t) for t in terms)


def retrieve_faq_context(db: Session, query: str, top_k: int = 5) -> str:
	# Tokenize query and score FAQs by simple term frequency over question+answer
	terms = [t for t in query.lower().split() if t]
	faqs: List[FAQ] = db.query(FAQ).all()
	if not faqs:
		return ""
	if not terms:
		selected = faqs[:top_k]
	else:
		scored: List[Tuple[int, FAQ]] = []
		for f in faqs:
			joined = f"{f.question} {f.answer}"
			s = _score(joined, terms)
			if s > 0:
				scored.append((s, f))
		scored.sort(key=lambda x: x[0], reverse=True)
		selected = [f for _, f in scored[:top_k]]

	if not selected:
		return ""

	context_parts: List[str] = []
	for f in selected:
		context_parts.append(f"Q: {f.question}\nA: {f.answer}")
	return "\n\n".join(context_parts)
