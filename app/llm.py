from transformers import pipeline
import torch

DEVICE = 0 if torch.cuda.is_available() else -1
print(f"Using device: {'GPU' if DEVICE == 0 else 'CPU'}")

print('Loading LLM (this may take a moment)...')
llm_pipeline = pipeline(
    'text2text-generation',
    model='google/flan-t5-base',
    device=DEVICE,
    max_new_tokens=256
)
print('LLM loaded successfully')

def build_prompt(context_chunks: list, question: str) -> str:
    if not context_chunks:
        return question
    context = '\n\n'.join([chunk['text'] for chunk in context_chunks])
    return f"""You are a medical document assistant.
Answer the question using ONLY the context below.
If the answer is not in the context, say: Not found in document.

Context:
{context}

Question: {question}

Answer:"""

def generate_answer(context_chunks: list, question: str) -> str:
    if not context_chunks:
        return 'No documents uploaded yet. Please upload a PDF first.'
    prompt = build_prompt(context_chunks, question)
    try:
        result = llm_pipeline(prompt)
        return result[0]['generated_text'].strip()
    except Exception as e:
        return f'Error generating answer: {str(e)}'
