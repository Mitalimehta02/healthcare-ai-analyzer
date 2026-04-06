import spacy
from typing import List, Dict

try:
    nlp = spacy.load('en_core_web_sm')
    print('NLP model loaded: en_core_web_sm')
except OSError:
    print('ERROR: Run: python -m spacy download en_core_web_sm')
    nlp = None

def extract_medical_entities(text: str) -> List[Dict]:
    if nlp is None:
        return []
    doc = nlp(text[:500000])
    entities = []
    seen = set()
    for ent in doc.ents:
        clean = ent.text.strip()
        if len(clean) > 2 and clean not in seen:
            entities.append({'text': clean, 'label': ent.label_,
                           'start': ent.start_char, 'end': ent.end_char})
            seen.add(clean)
    return entities

def group_entities_by_type(entities: List[Dict]) -> Dict:
    grouped = {}
    for ent in entities:
        label = ent['label']
        if label not in grouped:
            grouped[label] = []
        grouped[label].append(ent['text'])
    return grouped
