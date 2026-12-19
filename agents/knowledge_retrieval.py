"""
Agent 2: Knowledge / Retrieval (RAG)
Changes per client: Connects to client's own data and vector stores.
Retrieves relevant policies, specs, contracts, and knowledge chunks to ground Worker and Validator.
"""

import time
from typing import List, Optional
from core.types import IntakeResult, RetrievalResult, KnowledgeChunk, Category
from core.knowledge_base import KnowledgeBase

class KnowledgeRetrievalAgent:
    """
    Knowledge Retrieval Agent:
    - Formulates targeted queries based on Intake intent & entities.
    - Searches the client's proprietary knowledge base (RAG).
    - Assembles Ground Truth context used by Worker to draft answers
      and by the Validator to audit claims.
    """

    def __init__(self, kb: Optional[KnowledgeBase] = None):
        self.kb = kb if kb is not None else KnowledgeBase()

    def process(self, intake: IntakeResult, top_k: int = 3) -> RetrievalResult:
        start_time = time.time()

        # Build search query from sanitized text and intent
        query = self._formulate_query(intake)
        
        # Search client documents with category preference
        results = self.kb.search(query=query, category=intake.detected_category, top_k=top_k)
        
        chunks: List[KnowledgeChunk] = []
        scores: List[float] = []

        for chunk, score in results:
            chunk.score = score
            chunks.append(chunk)
            scores.append(score)

        avg_score = sum(scores) / len(scores) if scores else 0.0

        # Construct ground truth text block for downstream agents
        context_parts = []
        for i, c in enumerate(chunks, 1):
            context_parts.append(f"--- Document Source {i}: [{c.title}] ({c.id}) ---\n{c.content}")
        
        ground_truth_context = "\n\n".join(context_parts) if context_parts else "No matching knowledge base documents found."
        duration_ms = (time.time() - start_time) * 1000.0

        return RetrievalResult(
            query=query,
            chunks=chunks,
            retrieval_score=avg_score,
            ground_truth_context=ground_truth_context,
            processing_time_ms=duration_ms
        )

    def _formulate_query(self, intake: IntakeResult) -> str:
        # Combine intent keywords with key entities
        parts = [intake.intent.replace("_", " ")]
        
        # Extract keywords from sanitized text
        text_words = [w for w in intake.sanitized_text.split() if len(w) > 3][:8]
        parts.extend(text_words)

        for key, val in intake.extracted_entities.items():
            if isinstance(val, list):
                parts.extend([str(item) for item in val[:3]])
        
        return " ".join(parts)
