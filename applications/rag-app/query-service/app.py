from fastapi import FastAPI, Response, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
import os
import time
from collections import deque

from openai import OpenAI
from langchain_qdrant import QdrantVectorStore
from langchain_openai import OpenAIEmbeddings

from prometheus_client import (
    Counter,
    Histogram,
    Gauge,
    generate_latest,
    CONTENT_TYPE_LATEST
)


load_dotenv()

app = FastAPI()
client = OpenAI()

QDRANT_URL = os.getenv("QDRANT_URL")
COLLECTION_NAME = "learning_vectors"
EMBEDDING_MODEL = "text-embedding-3-large"


# -----------------------------
# In-memory question capture
# -----------------------------
# This is for demo / POC.
# For production, send this to Loki, ELK, OpenSearch, PostgreSQL, etc.
RECENT_QUESTIONS = deque(maxlen=100)


# -----------------------------
# Prometheus Metrics
# -----------------------------

QUERY_REQUESTS_TOTAL = Counter(
    "rag_query_requests_total",
    "Total number of /query requests received"
)

QUERY_ERRORS_TOTAL = Counter(
    "rag_query_errors_total",
    "Total number of errors while processing /query requests"
)

QUERY_DURATION_SECONDS = Histogram(
    "rag_query_duration_seconds",
    "Time taken to answer RAG query requests",
    buckets=[0.1, 0.5, 1, 2, 5, 10, 20, 30, 60]
)

QUESTIONS_CAPTURED_TOTAL = Counter(
    "rag_questions_captured_total",
    "Total number of user questions captured"
)

QUESTION_LENGTH_CHARS = Histogram(
    "rag_question_length_chars",
    "Length of user questions in characters",
    buckets=[10, 50, 100, 200, 500, 1000, 2000]
)

LAST_QUERY_DURATION_SECONDS = Gauge(
    "rag_last_query_duration_seconds",
    "Duration of the most recent successful query request"
)

RETRIEVED_DOCS_COUNT = Histogram(
    "rag_retrieved_docs_count",
    "Number of documents retrieved from vector database",
    buckets=[0, 1, 2, 3, 4, 5, 10]
)


class QueryRequest(BaseModel):
    question: str


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "rag-query-service",
        "qdrant_url_configured": bool(QDRANT_URL),
        "collection_name": COLLECTION_NAME,
        "embedding_model": EMBEDDING_MODEL
    }


@app.get("/metrics")
def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


@app.get("/questions")
def get_recent_questions():
    """
    Shows recently asked questions.

    This is useful for demo/debugging.
    Prometheus should not be used to store raw question text.
    """
    return {
        "total_recent_questions": len(RECENT_QUESTIONS),
        "questions": list(RECENT_QUESTIONS)
    }


@app.post("/query")
def query_rag(payload: QueryRequest):
    start_time = time.time()

    QUERY_REQUESTS_TOTAL.inc()
    QUESTIONS_CAPTURED_TOTAL.inc()
    QUESTION_LENGTH_CHARS.observe(len(payload.question))

    RECENT_QUESTIONS.append({
        "question": payload.question,
        "timestamp": int(time.time())
    })

    try:
        embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)

        vector_db = QdrantVectorStore.from_existing_collection(
            url=QDRANT_URL,
            collection_name=COLLECTION_NAME,
            embedding=embeddings
        )

        docs = vector_db.similarity_search(payload.question)

        RETRIEVED_DOCS_COUNT.observe(len(docs))

        context = "\n\n".join(
            f"{d.page_content}\n(Page: {d.metadata.get('page_label')})"
            for d in docs
        )

        system_prompt = f"""
        Answer ONLY using the context below.
        If the answer is not present, say so clearly.

        Context:
        {context}
        """

        response = client.chat.completions.create(
            model="gpt-4.1",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": payload.question},
            ]
        )

        answer = response.choices[0].message.content

        duration = time.time() - start_time

        QUERY_DURATION_SECONDS.observe(duration)
        LAST_QUERY_DURATION_SECONDS.set(duration)

        return {
            "answer": answer,
            "duration_seconds": round(duration, 3),
            "retrieved_docs": len(docs)
        }

    except Exception as e:
        QUERY_ERRORS_TOTAL.inc()
        duration = time.time() - start_time
        QUERY_DURATION_SECONDS.observe(duration)

        raise HTTPException(
            status_code=500,
            detail=f"Query processing failed: {str(e)}"
        )
