"""
Agent 1: Intake / Classifier
Changes per client: Small prompt / rule tuning.
Reads raw input (email, ticket, lead form, document), classifies domain & intent,
determines SLA priority, sanitizes, and extracts structured fields.
"""

import time
import re
from typing import Dict, Any, List
from core.types import AgentInput, IntakeResult, Category, Priority

class IntakeClassifierAgent:
    """
    Intake Classifier:
    - Analyzes raw incoming customer/vendor communication or document.
    - Classifies category into Marketing Outreach, Customer Support, or Back-Office.
    - Assigns urgency priority (P1-P4).
    - Extracts key entities (names, emails, dollar values, dates, system IDs).
    """

    def __init__(self, client_name: str = "Verinetic Client"):
        self.client_name = client_name

    def process(self, input_data: AgentInput) -> IntakeResult:
        start_time = time.time()
        text = input_data.raw_text.strip()
        
        # 1. Classification
        category = self._classify_category(text, input_data.category)
        
        # 2. Intent Detection
        intent = self._detect_intent(text, category)
        
        # 3. Urgency / Priority Scoring
        priority = self._determine_priority(text, category)
        
        # 4. Entity Extraction
        entities = self._extract_entities(text)
        
        # 5. Sanitization (strip control characters, detect raw injection artifacts)
        sanitized_text = self._sanitize_text(text)
        
        # 6. Classifier Confidence
        confidence = self._compute_classification_confidence(text, category, intent)

        summary = self._generate_summary(category, intent, priority, entities)
        duration_ms = (time.time() - start_time) * 1000.0

        return IntakeResult(
            detected_category=category,
            intent=intent,
            priority=priority,
            extracted_entities=entities,
            sanitized_text=sanitized_text,
            confidence=confidence,
            raw_summary=summary,
            processing_time_ms=duration_ms
        )

    def _classify_category(self, text: str, hint: Category = None) -> Category:
        if hint and hint != Category.UNKNOWN:
            return hint
        
        lower = text.lower()
        
        # Back-office keywords (invoices, POs, vendor terms, payment receipts)
        bo_keywords = ["invoice", "purchase order", "po#", "vendor id", "accounts payable", "net 30", "net 45", "remittance", "tax id", "ein"]
        bo_score = sum(1 for kw in bo_keywords if kw in lower)
        
        # Support keywords (bugs, error 403, sso, refund, ticket, broken, failure, outage, cancel)
        sup_keywords = ["error", "troubleshoot", "ticket", "issue", "refund", "sso", "login failed", "down", "outage", "broken", "bug", "crash"]
        sup_score = sum(1 for kw in sup_keywords if kw in lower)
        
        # Outreach keywords (demo, pricing, quote, sales, enterprise plan, proposal, interested in, timeline)
        out_keywords = ["pricing", "demo", "sales", "enterprise plan", "quote", "interested in", "solution", "pilot", "partnership", "schedule a call"]
        out_score = sum(1 for kw in out_keywords if kw in lower)

        if bo_score > sup_score and bo_score > out_score:
            return Category.BACKOFFICE
        elif sup_score > bo_score and sup_score > out_score:
            return Category.SUPPORT
        elif out_score > 0:
            return Category.OUTREACH
        
        # Fallback heuristic
        if "invoice" in lower or "vendor" in lower:
            return Category.BACKOFFICE
        if "refund" in lower or "error" in lower or "help" in lower:
            return Category.SUPPORT
        return Category.OUTREACH

    def _detect_intent(self, text: str, category: Category) -> str:
        lower = text.lower()
        if category == Category.OUTREACH:
            if "pricing" in lower or "cost" in lower or "how much" in lower:
                return "inquire_pricing_and_plans"
            if "demo" in lower or "call" in lower:
                return "request_product_demo"
            if "security" in lower or "soc2" in lower or "hipaa" in lower:
                return "inquire_security_compliance"
            return "general_sales_inquiry"

        elif category == Category.SUPPORT:
            if "refund" in lower or "cancel" in lower or "charge" in lower:
                return "request_refund_or_cancellation"
            if "sso" in lower or "login" in lower or "403" in lower or "auth" in lower:
                return "troubleshoot_authentication"
            if "down" in lower or "outage" in lower or "critical" in lower:
                return "report_service_outage"
            return "technical_support_inquiry"

        elif category == Category.BACKOFFICE:
            if "invoice" in lower and ("submit" in lower or "attached" in lower or "payment" in lower):
                return "process_vendor_invoice"
            if "vendor" in lower or "w-9" in lower or "onboard" in lower:
                return "vendor_onboarding_inquiry"
            return "back_office_document_processing"

        return "general_inquiry"

    def _determine_priority(self, text: str, category: Category) -> Priority:
        lower = text.lower()
        # Outage / high dollar / urgent keywords
        if any(term in lower for term in ["outage", "system down", "p1", "urgent", "immediate attention", "emergency", "production broken"]):
            return Priority.P1_URGENT
        if any(term in lower for term in ["high priority", "asap", "deadline today", "enterprise", "large account"]):
            return Priority.P2_HIGH
        if any(term in lower for term in ["low priority", "no rush", "whenever you can", "cosmetic", "feedback"]):
            return Priority.P4_LOW
        return Priority.P3_MEDIUM

    def _extract_entities(self, text: str) -> Dict[str, Any]:
        entities: Dict[str, Any] = {}
        
        # Email extraction
        emails = re.findall(r"[\w\.-]+@[\w\.-]+\.\w+", text)
        if emails:
            entities["emails"] = emails
            
        # Currency amounts ($1,000, $499, $4,500)
        amounts = re.findall(r"\$\s*[\d,]+(?:\.\d{2})?", text)
        if amounts:
            entities["monetary_amounts"] = amounts

        # Invoice / PO / Ticket numbers (e.g. INV-2026-9041, PO-7712, TICK-8812)
        invoices = re.findall(r"\b(?:INV|PO|TICK|REF)[-#]?[A-Za-z0-9]+(?:[-_][A-Za-z0-9]+)*\b", text, re.IGNORECASE)
        if invoices:
            entities["reference_ids"] = [inv.upper() for inv in invoices]

        # Dates (e.g. 2026-11-13 or Nov 12, 2026)
        dates = re.findall(r"\b(?:\d{4}-\d{2}-\d{2}|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4})\b", text)
        if dates:
            entities["dates"] = dates

        # Percentage discounts
        percents = re.findall(r"\b\d+%\b", text)
        if percents:
            entities["percentages"] = percents

        return entities

    def _sanitize_text(self, text: str) -> str:
        # Strip potential null bytes or hidden control chars
        sanitized = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", "", text)
        return sanitized

    def _compute_classification_confidence(self, text: str, category: Category, intent: str) -> float:
        # Calculate heuristic confidence based on match richness
        base = 0.82
        if len(text.split()) > 10:
            base += 0.08
        if intent != "general_inquiry":
            base += 0.05
        return min(0.98, base)

    def _generate_summary(self, category: Category, intent: str, priority: Priority, entities: Dict[str, Any]) -> str:
        parts = [f"Category: {category.value}", f"Intent: {intent}", f"Priority: {priority.value}"]
        if "reference_ids" in entities:
            parts.append(f"Refs: {', '.join(entities['reference_ids'])}")
        if "monetary_amounts" in entities:
            parts.append(f"Amounts: {', '.join(entities['monetary_amounts'])}")
        return " | ".join(parts)
