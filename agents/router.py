"""
Agent 5: Router (Reusable Flagship Asset)
Changes per client: NO - Same logic across all clients. This is our proprietary core asset.
Decides: Send automatically (AUTO_DISPATCH) or send to a human for review (HUMAN_REVIEW)
based on the Validator's confidence score and safety flags.
"""

import time
from typing import Optional
from core.types import (
    ValidationResult, RouterDecision, RoutingDecisionType, 
    FlagSeverity, Category
)

class RouterAgent:
    """
    Router Agent:
    Evaluates the Validator's multi-agent confidence score and risk profile.
    Decides whether the action is safe for direct dispatch or requires human oversight.
    """

    def __init__(self, confidence_threshold: float = 0.85):
        self.confidence_threshold = confidence_threshold

    def process(self, validation: ValidationResult, category: Category = Category.UNKNOWN) -> RouterDecision:
        start_time = time.time()
        
        has_critical = any(f.severity == FlagSeverity.CRITICAL for f in validation.flags)
        has_warning = any(f.severity == FlagSeverity.WARNING for f in validation.flags)
        confidence = validation.confidence_score

        # 1. Blocked condition (severe safety / injection violation)
        has_injection_risk = any(f.code == "SYSTEM_PROMPT_LEAK_RISK" for f in validation.flags)
        if has_injection_risk or validation.guardrail_score < 0.50:
            decision = RoutingDecisionType.BLOCKED
            justification = f"Security guardrail triggered. Guardrail score: {validation.guardrail_score:.2f}. Automated execution halted."
            target = "Security Quarantine & Audit Log"
            requires_human = True
            escalation = "Critical safety violation. Review attacker payload and guardrail telemetry."

        # 2. Human Review condition (failed verification or below threshold)
        elif has_critical or (confidence < self.confidence_threshold):
            decision = RoutingDecisionType.HUMAN_REVIEW
            flag_summaries = [f"[{f.code}]: {f.message}" for f in validation.flags if f.severity in (FlagSeverity.CRITICAL, FlagSeverity.WARNING)]
            reasons = "; ".join(flag_summaries) if flag_summaries else f"Confidence ({confidence:.2f}) below threshold ({self.confidence_threshold:.2f})"
            justification = f"Validator detected reliability risks: {reasons}"
            
            # Destination queue based on category
            if category == Category.OUTREACH:
                target = "Sales Operations / Account Executive Approval Queue"
                escalation = "Commercial terms discrepancy or unapproved pricing/discount."
            elif category == Category.SUPPORT:
                target = "Tier-2 Technical / Billing Supervisor Queue"
                escalation = "Refund policy exception or ungrounded SLA escalation."
            elif category == Category.BACKOFFICE:
                target = "Accounts Payable Review & Exception Queue"
                escalation = "Invoice three-way match mismatch or missing purchase order."
            else:
                target = "General Human-in-the-Loop Review Queue"
                escalation = "Low model confidence."

            requires_human = True

        # 3. Auto Dispatch condition (Fully verified, high confidence, no critical flags)
        else:
            decision = RoutingDecisionType.AUTO_DISPATCH
            justification = (
                f"Verification passed: confidence {confidence:.2f} >= threshold {self.confidence_threshold:.2f}. "
                f"No critical flags. Faithfulness: {validation.faithfulness_score:.2f}, Safety: {validation.guardrail_score:.2f}."
            )
            if category == Category.OUTREACH:
                target = "Outbound Email Dispatcher / CRM Webhook"
            elif category == Category.SUPPORT:
                target = "Helpdesk Ticket Auto-Reply (Zendesk / Freshdesk API)"
            elif category == Category.BACKOFFICE:
                target = "ERP Accounts Payable Auto-Disbursement (SAP / NetSuite API)"
            else:
                target = "Production API Dispatcher"

            requires_human = False
            escalation = None

        duration_ms = (time.time() - start_time) * 1000.0

        return RouterDecision(
            action=decision,
            actual_confidence=confidence,
            confidence_threshold=self.confidence_threshold,
            justification=justification,
            target_destination=target,
            requires_human_approval=requires_human,
            escalation_reason=escalation,
            processing_time_ms=duration_ms
        )
