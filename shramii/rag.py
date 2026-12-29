import json
import re
from pathlib import Path

from langchain_core.documents import Document

FAQ = Path(__file__).resolve().parents[1] / "data" / "faq.json"


class FAQRetriever:
    """Conservative multilingual phrase retrieval over a tiny closed FAQ."""

    def __init__(self, path=FAQ):
        self.documents = [
            Document(page_content=row["en"], metadata=row)
            for row in json.loads(Path(path).read_text(encoding="utf-8"))
        ]

    def retrieve(self, question: str) -> Document | None:
        q = " ".join(question.casefold().split())
        ranked = []
        for doc in self.documents:
            hits = [
                phrase
                for phrase in doc.metadata["keywords"]
                if re.search(r"(?<!\w)" + re.escape(phrase.casefold()) + r"(?!\w)", q)
            ]
            if hits:
                ranked.append((max(map(len, hits)), doc))
        ranked.sort(key=lambda item: item[0], reverse=True)
        if not ranked or (len(ranked) > 1 and ranked[0][0] == ranked[1][0]):
            return None
        return ranked[0][1]

    def answer(self, question, language):
        doc = self.retrieve(question)
        if not doc:
            return None
        return doc.metadata[language], doc.metadata["id"]
