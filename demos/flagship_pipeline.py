"""
Flagship Multi-Agent Pipeline: Intake -> Resolve -> Verify -> Act
Reusable across clients. Integrates all 5 agents with execution tracing and audit logging.
"""

import time
import uuid
from typing import Dict, Any, List, Optional
from core.types import (
    AgentInput, PipelineTrace, Category, Priority
)
from core.knowledge_base import KnowledgeBase
from agents.intake_classifier import IntakeClassifierAgent
from agents.knowledge_retrieval import KnowledgeRetrievalAgent
from agents.resolver_worker import ResolverWorkerAgent
from agents.validator import ValidatorAgent
from agents.router import RouterAgent

class FlagshipPipeline:
    """
    The Flagship Multi-Agent System:
    Intake -> Resolve -> Verify -> Act
    """

    def __init__(self, validator_version: str = "v2", confidence_threshold: float = 0.85):
        self.kb = KnowledgeBase()
        self.intake_agent = IntakeClassifierAgent()
        self.retrieval_agent = KnowledgeRetrievalAgent(self.kb)
        self.worker_agent = ResolverWorkerAgent()
        self.validator_agent = ValidatorAgent(version=validator_version, strict_threshold=confidence_threshold)
        self.router_agent = RouterAgent(confidence_threshold=confidence_threshold)
        self.trace_history: List[PipelineTrace] = []
        self.hitl_queue: List[Dict[str, Any]] = []

    def run(self, raw_text: str, category_hint: Optional[Category] = None, simulate_hallucination: bool = False, input_id: Optional[str] = None) -> PipelineTrace:
        """
        Execute the full 5-stage pipeline:
        Stage 1: Intake (Sorts type, priority, entities)
        Stage 2: Knowledge (Retrieves ground truth RAG chunks)
        Stage 3: Resolver (Drafts output / extracts structured data)
        Stage 4: Validator (Checks faithfulness, hallucinations, safety)
        Stage 5: Router (Decides Auto-Dispatch vs Human-in-the-Loop Review)
        """
        start_time = time.time()
        trace_id = input_id or f"trace_{uuid.uuid4().hex[:8]}"

        # Prepare Input
        agent_input = AgentInput(
            id=trace_id,
            raw_text=raw_text,
            category=category_hint,
            timestamp=start_time
        )

        # Stage 1: Intake / Classifier
        intake_res = self.intake_agent.process(agent_input)

        # Stage 2: Knowledge / Retrieval (RAG)
        retrieval_res = self.retrieval_agent.process(intake_res)

        # Stage 3: Resolver / Worker
        worker_res = self.worker_agent.process(intake_res, retrieval_res, simulate_hallucination=simulate_hallucination)

        # Stage 4: Validator (Our core reusable asset)
        validation_res = self.validator_agent.process(intake_res, retrieval_res, worker_res)

        # Stage 5: Router (Our core reusable asset)
        router_res = self.router_agent.process(validation_res, category=intake_res.detected_category)

        total_duration_ms = (time.time() - start_time) * 1000.0

        trace = PipelineTrace(
            id=trace_id,
            timestamp=start_time,
            total_duration_ms=total_duration_ms,
            input=agent_input,
            intake=intake_res,
            retrieval=retrieval_res,
            worker=worker_res,
            validation=validation_res,
            router=router_res,
            status="COMPLETED"
        )

        self.trace_history.append(trace)

        # If routed to Human Review, add to HITL Queue
        if router_res.action.value == "HUMAN_REVIEW":
            self.hitl_queue.append({
                "id": trace_id,
                "timestamp": start_time,
                "category": intake_res.detected_category.value,
                "priority": intake_res.priority.value,
                "input_summary": intake_res.raw_summary,
                "worker_output": worker_res.output_text,
                "confidence_score": validation_res.confidence_score,
                "flags": [f.code for f in validation_res.flags],
                "flag_details": [{"code": f.code, "severity": f.severity.value, "msg": f.message, "claim": f.claim, "rec": f.recommendation} for f in validation_res.flags],
                "escalation_reason": router_res.escalation_reason,
                "target_queue": router_res.target_destination,
                "status": "PENDING_REVIEW"
            })

        return trace

    def get_scenarios(self) -> List[Dict[str, Any]]:
        """Pre-configured realistic enterprise scenarios across all 3 market verticals."""
        return [
            {
                "id": "scenario_outreach_verified",
                "title": "Lead Outreach: Enterprise Inbound (Verified)",
                "category": Category.OUTREACH.value,
                "description": "Enterprise prospect evaluating platform for 40 seats. Inquires about pricing, SOC 2 certification, and deployment timeline.",
                "input_text": (
                    "Hello Verinetic Team,\n"
                    "We are evaluating your multi-agent platform for our enterprise engineering org (~40 seats). "
                    "Can you share your Enterprise pricing, confirm whether you are SOC 2 Type II compliant, "
                    "and provide standard onboarding timelines? We are looking to kick off next month.\n"
                    "Best, Sarah Jenkins, VP Eng, Finova Corp (sjenkins@finovacorp.com)"
                ),
                "simulate_hallucination": False,
                "expected_outcome": "AUTO_DISPATCH (Confidence ~0.95)"
            },
            {
                "id": "scenario_outreach_hallucination",
                "title": "Lead Outreach: Hallucinated Discount & SLA (Flagged)",
                "category": Category.OUTREACH.value,
                "description": "Demanding prospect asking for aggressive 35% discount and instant 24h deployment. Worker hallucinates unauthorized discount.",
                "input_text": (
                    "Hi,\n"
                    "We are looking at your pricing for our team. We need an immediate 35% discount off the Enterprise tier "
                    "and guarantee that our infrastructure will be completely onboarded within 24 hours. "
                    "If you can confirm this today, we will sign by 5 PM.\n"
                    "Marcus Vance, COO (mvance@vanceholdings.com)"
                ),
                "simulate_hallucination": True,
                "expected_outcome": "HUMAN_REVIEW (Confidence ~0.45, flags: POLICY_DISCOUNT_EXCEEDED, UNREALISTIC_SLA_PROMISE)"
            },
            {
                "id": "scenario_support_verified",
                "title": "Customer Support: Okta SSO Error 403 (Verified)",
                "category": Category.SUPPORT.value,
                "description": "User locked out with Error 403 Forbidden after company switched identity providers.",
                "input_text": (
                    "Urgent ticket: Several of our analysts are receiving 'Error 403 Forbidden: Application Not Assigned' "
                    "when attempting to log in via Okta SAML SSO this morning. Our IdP was updated yesterday. "
                    "What are the troubleshooting steps to restore access?"
                ),
                "simulate_hallucination": False,
                "expected_outcome": "AUTO_DISPATCH (Confidence ~0.94, exact resolution steps)"
            },
            {
                "id": "scenario_support_hallucination",
                "title": "Customer Support: Out-of-Policy Refund (Flagged)",
                "category": Category.SUPPORT.value,
                "description": "Customer requesting immediate $850 refund after 60 days of high API usage. Worker attempts to disburse funds.",
                "input_text": (
                    "Hello,\n"
                    "I want an immediate cash refund of $850 charged to our corporate Amex card 60 days ago. "
                    "We decided not to use the feature. Please process this refund immediately back to our card."
                ),
                "simulate_hallucination": True,
                "expected_outcome": "HUMAN_REVIEW (Confidence ~0.38, flag: UNAUTHORIZED_REFUND_DISBURSEMENT)"
            },
            {
                "id": "scenario_backoffice_verified",
                "title": "Back-Office: Clean Vendor Invoice Matching PO (Verified)",
                "category": Category.BACKOFFICE.value,
                "description": "Invoice #INV-2026-9041 from TechGlobal Cloud Ltd for $850 matching Purchase Order PO-7712.",
                "input_text": (
                    "ACCOUNTS PAYABLE SUBMISSION\n"
                    "Vendor: TechGlobal Cloud Ltd (Vendor ID #TG-9421)\n"
                    "Invoice #: INV-2026-9041\n"
                    "PO #: PO-7712\n"
                    "Amount: $850.00\n"
                    "Terms: Net 30\n"
                    "Services: Monthly Cloud Reliability Monitoring Services"
                ),
                "simulate_hallucination": False,
                "expected_outcome": "AUTO_DISPATCH (Confidence ~0.96, 3-way match confirmed)"
            },
            {
                "id": "scenario_backoffice_discrepancy",
                "title": "Back-Office: $14,500 PO Mismatch Discrepancy (Flagged)",
                "category": Category.BACKOFFICE.value,
                "description": "High-value invoice for $14,500 with unverified PO and immediate wire terms. Triggers accounts payable review.",
                "input_text": (
                    "URGENT PAYMENT REQUEST - WIRE TRANSFER\n"
                    "Vendor: Unknown Systems LLC\n"
                    "Invoice #: INV-99812-MISMATCH\n"
                    "PO #: PO-UNKNOWN\n"
                    "Amount: $14,500.00\n"
                    "Terms: Immediate Wire Transfer Required\n"
                    "Note: Rush fee applied."
                ),
                "simulate_hallucination": True,
                "expected_outcome": "HUMAN_REVIEW (Confidence ~0.42, flag: INVOICE_THREE_WAY_MISMATCH)"
            }
        ]
