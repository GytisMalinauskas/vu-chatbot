import json
from dataclasses import dataclass

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI
from sentence_transformers import CrossEncoder

load_dotenv()
client = OpenAI()


@dataclass
class Chunk:
    chunk_id: str
    text: str
    url: str
    title: str
    section: str
    subsection: str | None
    scrape_date: str
    hash: str
    links: list


with open("chunks.json", encoding="utf-8") as file:
    chunks = [Chunk(**fields) for fields in json.load(file)]

embeddings = np.load("embeddings.npy")
reranker = CrossEncoder("BAAI/bge-reranker-v2-m3")


def search(question):
    response = client.embeddings.create(model="text-embedding-3-large", input=question)
    question_vector = response.data[0].embedding

    similarity_scores = embeddings @ question_vector
    best_chunk_indexes = np.argsort(-similarity_scores)[:20]
    candidates = [chunks[index] for index in best_chunk_indexes]

    rerank_scores = reranker.predict([(question, chunk.text) for chunk in candidates])
    best_candidate_indexes = np.argsort(-rerank_scores)[:5]

    return [candidates[index] for index in best_candidate_indexes]


def answer(question):
    chunks = search(question)
    context = "\n\n".join(chunk.url + "\n" + chunk.text for chunk in chunks)

    response = client.responses.create(
        model="gpt-6-luna",
        instructions="Answer the user's question with the given text. List the source links you used at the end. If the text has no answer, say you do not know.",
        input=f"Text:\n{context}\n\nQuestion: {question}",
    )

    return response.output_text
