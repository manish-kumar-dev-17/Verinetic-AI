"""
Verinetic AI - Lightweight RAG Knowledge Engine
Hybrid BM25 + Cosine Term Frequency Engine for Client Knowledge Bases
"""

import math
import re
from typing import List, Dict, Tuple, Optional
from core.types import KnowledgeChunk, Category

def tokenize(text: str) -> List[str]:
    """Normalize and tokenize text into words and alphanumeric tokens."""
    text = text.lower()
    tokens = re.findall(r"\b[a-z0-9_\-\$]{2,}\b", text)
    stopwords = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", 
        "of", "with", "by", "from", "up", "about", "into", "through", "during",
        "is", "are", "was", "were", "be", "been", "being", "have", "has", "had",
        "do", "does", "did", "can", "could", "should", "would", "will", "shall"
    }
    return [t for t in tokens if t not in stopwords]

class KnowledgeBase:
    """
    In-memory Hybrid Knowledge Store for Client RAG with BM25 scoring.
    Reusable across clients and easy to inject custom docs.
    """
    def __init__(self):
        self.chunks: Dict[str, KnowledgeChunk] = {}
        self.doc_tokens: Dict[str, List[str]] = {}
        self.doc_lengths: Dict[str, int] = {}
        self.avg_doc_length: float = 0.0
        self.inverted_index: Dict[str, List[str]] = {}
        self.idf: Dict[str, float] = {}
        self._load_default_client_data()

    def add_chunk(self, chunk: KnowledgeChunk) -> None:
        """Add and index a knowledge chunk."""
        self.chunks[chunk.id] = chunk
        tokens = tokenize(f"{chunk.title} {chunk.content} {' '.join(chunk.tags)}")
        self.doc_tokens[chunk.id] = tokens
        self.doc_lengths[chunk.id] = len(tokens)
        self._reindex()

    def _reindex(self) -> None:
        """Recompute inverted index and IDF weights."""
        N = len(self.chunks)
        if N == 0:
            return
        self.inverted_index.clear()
        total_len = sum(self.doc_lengths.values())
        self.avg_doc_length = total_len / N if N > 0 else 1.0

        doc_frequencies: Dict[str, int] = {}
        for doc_id, tokens in self.doc_tokens.items():
            unique_terms = set(tokens)
            for term in unique_terms:
                self.inverted_index.setdefault(term, []).append(doc_id)
                doc_frequencies[term] = doc_frequencies.get(term, 0) + 1

        self.idf.clear()
        for term, df in doc_frequencies.items():
            # Standard Lucene BM25 IDF formulation
            self.idf[term] = math.log(1.0 + (N - df + 0.5) / (df + 0.5))

    def search(self, query: str, category: Optional[Category] = None, top_k: int = 3) -> List[Tuple[KnowledgeChunk, float]]:
        """
        Search knowledge base using BM25 scoring with category filtering.
        Returns list of (KnowledgeChunk, score).
        """
        query_tokens = tokenize(query)
        if not query_tokens:
            return []

        k1 = 1.5
        b = 0.75
        scores: Dict[str, float] = {}

        for term in query_tokens:
            if term not in self.inverted_index:
                continue
            term_idf = self.idf.get(term, 0.0)
            matching_doc_ids = self.inverted_index[term]

            for doc_id in matching_doc_ids:
                chunk = self.chunks[doc_id]
                if category and chunk.category != category and chunk.category != Category.UNKNOWN:
                    continue

                # Term frequency in document
                tf = self.doc_tokens[doc_id].count(term)
                doc_len = self.doc_lengths.get(doc_id, 1)
                
                # BM25 term score
                num = tf * (k1 + 1.0)
                denom = tf + k1 * (1.0 - b + b * (doc_len / self.avg_doc_length))
                score = term_idf * (num / denom)

                scores[doc_id] = scores.get(doc_id, 0.0) + score

        # Sort by score descending
        sorted_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        results = []
        for doc_id, score in sorted_results[:top_k]:
            chunk = self.chunks[doc_id]
            # Normalize score roughly 0.0 to 1.0
            normalized_score = min(1.0, max(0.1, score / (score + 2.5)))
            results.append((chunk, normalized_score))
        return results

    def get_all_chunks(self) -> List[KnowledgeChunk]:
        return list(self.chunks.values())

    def _load_default_client_data(self) -> None:
        """Pre-load realistic ground truth data for the top 3 Upwork categories."""
        # 1. Marketing & Lead Outreach (Category 1)
        self.add_chunk(KnowledgeChunk(
            id="outreach_pricing_01",
            title="Enterprise & Mid-Market Pricing Plans 2026",
            category=Category.OUTREACH,
            tags=["pricing", "plans", "tier", "enterprise", "discounts"],
            content=(
                "Our flagship cloud platform has three standard tiers: "
                "1) Starter: $499/month (up to 5 users, standard support). "
                "2) Professional: $1,499/month (up to 25 users, priority SLA, advanced analytics). "
                "3) Enterprise: Custom pricing starting at $4,500/month (unlimited users, 99.99% SLA, dedicated customer engineer). "
                "Discount Policy: Account executives may grant a maximum of 10% annual prepayment discount. "
                "Discounts above 10% or custom payment terms require written VP of Sales approval."
            )
        ))
        self.add_chunk(KnowledgeChunk(
            id="outreach_security_02",
            title="Security, Compliance & Multi-Agent Architecture",
            category=Category.OUTREACH,
            tags=["security", "soc2", "hipaa", "compliance", "encryption", "sla"],
            content=(
                "Compliance certifications: SOC 2 Type II certified, ISO 27001, and HIPAA compliant. "
                "Data residency: US (Virginia, Oregon), EU (Frankfurt, Dublin), and APAC (Singapore). "
                "All customer data is encrypted in transit using TLS 1.3 and at rest with AES-256. "
                "We do not use customer data to train foundation models. Customer IP is isolated."
            )
        ))
        self.add_chunk(KnowledgeChunk(
            id="outreach_onboarding_03",
            title="Implementation Timelines & Professional Services",
            category=Category.OUTREACH,
            tags=["timeline", "implementation", "onboarding", "sla"],
            content=(
                "Standard onboarding duration is 2 to 3 weeks for Starter and Professional tiers. "
                "Enterprise deployments with custom CRM/ERP integrations require 4 to 6 weeks. "
                "Every customer receives a dedicated Solutions Architect during the 30-day kickoff period."
            )
        ))

        # 2. Customer Support (Category 2)
        self.add_chunk(KnowledgeChunk(
            id="support_refund_01",
            title="Customer Refund & Cancellation Policy",
            category=Category.SUPPORT,
            tags=["refund", "cancellation", "billing", "policy", "dispute"],
            content=(
                "Refund Policy: Subscriptions can be refunded within 14 calendar days of initial purchase or renewal if usage is below 1,000 API calls. "
                "After 14 days, refunds are not permitted, but service can be cancelled effective next billing cycle. "
                "Exceptions require supervisor tier-2 review. Under no circumstances can frontline agents issue refunds exceeding $250 without approval."
            )
        ))
        self.add_chunk(KnowledgeChunk(
            id="support_sla_02",
            title="Support Response Times & SLA Commitments",
            category=Category.SUPPORT,
            tags=["sla", "priority", "uptime", "tickets", "response-time"],
            content=(
                "P1 Urgent (Service Outage): 15-minute response time, 24/7/365 coverage. Dedicated bridge. "
                "P2 High (Core feature degraded): 2-hour response time during business hours. "
                "P3 Medium (Minor defect, workaround available): 8-hour response time. "
                "P4 Low (General inquiry, cosmetic issue): 24-hour response time."
            )
        ))
        self.add_chunk(KnowledgeChunk(
            id="support_sso_03",
            title="SSO & Authentication Troubleshooting Guide",
            category=Category.SUPPORT,
            tags=["sso", "saml", "okta", "azure-ad", "login", "error-403"],
            content=(
                "Troubleshooting SAML 2.0 / Okta / Azure AD errors: "
                "Error 403 Forbidden: Indicates user is not assigned to the Verinetic app in the Identity Provider dashboard. "
                "Clock Skew Error: Server time and IdP time difference exceeds 300 seconds. Enable NTP sync on IdP. "
                "Certificate Expired: Regenerate X.509 certificate in Verinetic Admin Console > Security > SSO Settings."
            )
        ))

        # 3. Back-Office Automation (Category 3)
        self.add_chunk(KnowledgeChunk(
            id="backoffice_ap_01",
            title="Accounts Payable & Invoice Approval Rules",
            category=Category.BACKOFFICE,
            tags=["invoice", "accounts-payable", "vendor", "po", "tax", "approval"],
            content=(
                "Three-Way Matching Policy: Invoices must match an approved Purchase Order (PO) and goods receipt within 2% variance or $50, whichever is lower. "
                "Invoices under $1,000 with matching PO are auto-approved for payment on Net 30 terms. "
                "Invoices over $1,000 or missing a valid PO must be flagged for Department Head review. "
                "Mandatory invoice fields: Vendor Name, Tax ID / EIN, Invoice Number, Issue Date, Due Date, Line Items, Total Amount."
            )
        ))
        self.add_chunk(KnowledgeChunk(
            id="backoffice_vendor_02",
            title="Approved Vendor Catalog & Payment Terms",
            category=Category.BACKOFFICE,
            tags=["vendor", "contract", "terms", "banking", "procurement"],
            content=(
                "Approved Vendors: "
                "1) TechGlobal Cloud Ltd: Vendor ID #TG-9421, Terms Net 30, USD, Tax ID: XX-XXXX129. "
                "2) Apex Logistics Inc: Vendor ID #AL-3810, Terms Net 45, USD, Tax ID: XX-XXXX782. "
                "3) DataStream Systems: Vendor ID #DS-1094, Terms Net 15, USD, Tax ID: XX-XXXX551. "
                "Any wire transfer or payment change request must be verified with secondary callback verification to prevent payment fraud."
            )
        ))
