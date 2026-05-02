import re
from functools import lru_cache

import spacy
from spacy.language import Language
from spacy.pipeline import EntityRuler


MEDICAL_PATTERNS = [
    {"label": "MEDICATION", "pattern": "metformin"},
    {"label": "MEDICATION", "pattern": "insulin"},
    {"label": "MEDICATION", "pattern": "atorvastatin"},
    {"label": "LAB_TEST", "pattern": "hba1c"},
    {"label": "LAB_TEST", "pattern": "creatinine"},
    {"label": "LAB_TEST", "pattern": "glucose"},
    {"label": "CONDITION", "pattern": "diabetes"},
    {"label": "CONDITION", "pattern": "hypertension"},
]

LAB_VALUE_PATTERNS = [
    re.compile(r"\b(HbA1c|creatinine|glucose|hemoglobin)\s*[:=-]?\s*([0-9./]+%?|mg/dL|g/dL|mmol/L)?", re.IGNORECASE),
    re.compile(r"\b(BP|blood pressure)\s*[:=-]?\s*([0-9]{2,3}/[0-9]{2,3})", re.IGNORECASE),
]


@lru_cache
def get_nlp() -> Language:
    try:
        nlp = spacy.load("en_core_web_sm")
    except OSError:
        nlp = spacy.blank("en")
        nlp.add_pipe("sentencizer")

    if "entity_ruler" not in nlp.pipe_names:
        ruler = nlp.add_pipe("entity_ruler", before="ner" if "ner" in nlp.pipe_names else None)
        assert isinstance(ruler, EntityRuler)
        ruler.add_patterns(MEDICAL_PATTERNS)

    return nlp


def extract_medical_entities(text: str) -> list[dict]:
    nlp = get_nlp()
    doc = nlp(text[:750000])
    entities: list[dict] = []
    seen: set[tuple[str, str]] = set()

    for entity in doc.ents:
        cleaned = entity.text.strip()
        key = (cleaned.lower(), entity.label_)
        if len(cleaned) < 2 or key in seen:
            continue
        entities.append(
            {
                "text": cleaned,
                "label": entity.label_,
                "start": entity.start_char,
                "end": entity.end_char,
            }
        )
        seen.add(key)

    for pattern in LAB_VALUE_PATTERNS:
        for match in pattern.finditer(text):
            cleaned = " ".join(part for part in match.groups() if part).strip()
            key = (cleaned.lower(), "LAB_VALUE")
            if cleaned and key not in seen:
                entities.append({"text": cleaned, "label": "LAB_VALUE", "start": match.start(), "end": match.end()})
                seen.add(key)

    return entities


def extract_query_terms(question: str) -> list[str]:
    nlp = get_nlp()
    doc = nlp(question)
    terms = [entity.text.strip().lower() for entity in doc.ents if entity.text.strip()]
    if terms:
        return terms
    if "parser" in nlp.pipe_names:
        return [chunk.text.strip().lower() for chunk in doc.noun_chunks if len(chunk.text.strip()) > 2]
    return [token.text.strip().lower() for token in doc if token.is_alpha and len(token.text.strip()) > 2]
