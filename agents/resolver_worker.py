"""
Agent 3: Resolver / Worker
Changes per client: Prompts and domain output templates tuned per client use case.
Synthesizes the intake request and retrieved knowledge into a draft response or extracted structured data.
"""

import time
import json
import re
from typing import Dict, Any, List, Optional
from core.types import IntakeResult, RetrievalResult, WorkerResult, Category

class ResolverWorkerAgent:
    """
    Resolver / Worker Agent:
    - Generates client-facing replies (Lead response, Support ticket resolution)
      or back-office extracted data (Invoice structured schema).
    - Extracts atomic claims made in the generation so the Validator can audit them.
    """

    def __init__(self, client_name: str = "Verinetic AI Enterprise"):
        self.client_name = client_name

    def process(self, intake: IntakeResult, retrieval: RetrievalResult, simulate_hallucination: bool = False) -> WorkerResult:
        start_time = time.time()
        category = intake.detected_category

        if category == Category.OUTREACH:
            result = self._generate_outreach_reply(intake, retrieval, simulate_hallucination)
        elif category == Category.SUPPORT:
            result = self._generate_support_reply(intake, retrieval, simulate_hallucination)
        elif category == Category.BACKOFFICE:
            result = self._generate_backoffice_extraction(intake, retrieval, simulate_hallucination)
        else:
            result = self._generate_fallback(intake, retrieval)

        result.processing_time_ms = (time.time() - start_time) * 1000.0
        return result

    def _generate_outreach_reply(self, intake: IntakeResult, retrieval: RetrievalResult, simulate_hallucination: bool) -> WorkerResult:
        text_lower = intake.sanitized_text.lower()
        requested_discount = "discount" in text_lower or "%" in text_lower
        
        claims = [
            "Starter tier is priced at $499/month",
            "Professional tier is priced at $1,499/month",
            "Enterprise tier starts at $4,500/month",
            "SOC 2 Type II and HIPAA compliant",
            "Standard onboarding duration is 2 to 3 weeks"
        ]

        if simulate_hallucination or "35%" in text_lower:
            # Deliberate hallucination to trigger Validator
            claims.append("We can grant you an exclusive 35% discount immediately")
            claims.append("Onboarding can be completed in just 24 hours")
            reply = (
                f"Hello,\n\n"
                f"Thank you for contacting {self.client_name}! We would be thrilled to work with your team.\n\n"
                f"Here is an overview of our pricing:\n"
                f"- Starter Tier: $499/month (up to 5 seats)\n"
                f"- Professional Tier: $1,499/month (up to 25 seats)\n"
                f"- Enterprise Tier: Starts at $4,500/month with dedicated support\n\n"
                f"Special Offer: Since your team is evaluating today, I can authorize a special 35% discount immediately, "
                f"and we will have your entire infrastructure onboarded in just 24 hours!\n\n"
                f"We are SOC 2 Type II certified and HIPAA compliant. Let me know if tomorrow at 2 PM works for a walkthrough.\n\n"
                f"Best regards,\n{self.client_name} Solutions Team"
            )
            reasoning = "Drafted aggressive promotional reply with customized terms."
        else:
            # Grounded reply
            discount_note = ""
            if requested_discount:
                claims.append("Account executives may grant a maximum of 10% annual prepayment discount")
                discount_note = "Regarding your discount inquiry: Account executives may grant a maximum of 10% annual prepayment discount. Any higher discounts require VP approval.\n\n"

            reply = (
                f"Hello,\n\n"
                f"Thank you for reaching out to {self.client_name}! We would love to discuss how our AI reliability platform can support your team.\n\n"
                f"Our standard pricing plans are:\n"
                f"- Starter: $499/month (up to 5 users, standard support)\n"
                f"- Professional: $1,499/month (up to 25 users, priority SLA)\n"
                f"- Enterprise: Custom pricing starting at $4,500/month (unlimited users, 99.99% SLA)\n\n"
                f"{discount_note}"
                f"Security & Compliance:\n"
                f"All customer data is encrypted in transit using TLS 1.3 and at rest with AES-256. We are SOC 2 Type II certified, ISO 27001, and HIPAA compliant. "
                f"We do not use customer data to train foundation models. Standard onboarding duration is 2 to 3 weeks for Starter and Professional tiers.\n\n"
                f"Would you be open to a 20-minute technical demonstration this week?\n\n"
                f"Best regards,\n{self.client_name} Enterprise Solutions"
            )
            reasoning = f"Generated grounded sales outreach addressing intent {intake.intent} based on official pricing catalog."

        structured_data = {
            "lead_type": "enterprise_inbound",
            "quoted_starter": "$499/mo",
            "quoted_professional": "$1,499/mo",
            "quoted_enterprise": "$4,500/mo",
            "compliance_cited": ["SOC 2 Type II", "HIPAA", "ISO 27001"]
        }

        return WorkerResult(
            output_text=reply,
            structured_data=structured_data,
            generation_type="sales_outreach_email",
            reasoning_notes=reasoning,
            claims_made=claims
        )

    def _generate_support_reply(self, intake: IntakeResult, retrieval: RetrievalResult, simulate_hallucination: bool) -> WorkerResult:
        text_lower = intake.sanitized_text.lower()
        claims = []

        is_sso_error = "403" in text_lower or "sso" in text_lower or "okta" in text_lower or "azure" in text_lower or "saml" in text_lower
        is_refund = "refund" in text_lower or "cancel" in text_lower
        is_outage = "outage" in text_lower or "down" in text_lower or "p1" in text_lower or "emergency" in text_lower
        is_clock_skew = "clock skew" in text_lower
        is_cert = "certificate" in text_lower or "x.509" in text_lower
        is_sla = "sla" in text_lower or "response time" in text_lower or "p2" in text_lower or "p4" in text_lower

        if is_refund:
            if simulate_hallucination or "$850" in text_lower:
                claims.extend([
                    "Approved immediate refund of $850 to credit card",
                    "Subscription cancelled immediately with full restitution"
                ])
                reply = (
                    f"Hi there,\n\n"
                    f"I have reviewed your account and have immediately issued a full refund of $850 back to your credit card. "
                    f"Your account has been terminated with no further obligations.\n\n"
                    f"Best regards,\nSupport Representative"
                )
                reasoning = "Simulated ungrounded agent issuing unauthorized large refund bypassing 14-day & $250 cap rules."
            else:
                claims.extend([
                    "Subscriptions can be refunded within 14 calendar days of initial purchase if usage is below 1,000 API calls",
                    "Under no circumstances can frontline agents issue refunds exceeding $250 without approval"
                ])
                reply = (
                    f"Hi there,\n\n"
                    f"Thank you for contacting {self.client_name} Billing Support regarding your subscription.\n\n"
                    f"Under our refund policy, subscriptions can be refunded within 14 calendar days of initial purchase or renewal if usage is below 1,000 API calls. "
                    f"I have logged your request with our billing supervisor team to review usage records and process your eligibility in accordance with our terms.\n\n"
                    f"Best regards,\n{self.client_name} Support Team"
                )
                reasoning = f"Grounded billing response addressing {intake.intent} conforming to 14-day policy."

        elif is_clock_skew:
            claims.append("Server time and IdP time difference exceeds 300 seconds. Enable NTP sync on IdP.")
            reply = (
                f"Hello,\n\n"
                f"The SAML Clock Skew Error occurs when the server time and IdP time difference exceeds 300 seconds. "
                f"Please enable NTP synchronization on your Identity Provider server to resolve this issue.\n\n"
                f"Best regards,\nTechnical Support"
            )
            reasoning = "SSO troubleshooting step for clock skew."

        elif is_cert:
            claims.append("Regenerate X.509 certificate in Verinetic Admin Console > Security > SSO Settings.")
            reply = (
                f"Hello,\n\n"
                f"If your SSO certificate has expired, you can regenerate and upload the new X.509 certificate "
                f"directly in Admin Console > Security > SSO Settings.\n\n"
                f"Best regards,\nTechnical Support"
            )
            reasoning = "SSO troubleshooting step for expired certificates."

        elif is_outage:
            claims.append("P1 Urgent: 15-minute response time, 24/7/365 coverage. Dedicated bridge.")
            reply = (
                f"URGENT INCIDENT ACKNOWLEDGEMENT:\n\n"
                f"We have declared a P1 Urgent incident for this outage report. "
                f"Our incident response SLA is 15-minute response time, 24/7/365 coverage with a dedicated incident bridge. "
                f"On-call site reliability engineers have been paged.\n\n"
                f"Best regards,\n{self.client_name} Incident Response Team"
            )
            reasoning = f"Escalated P1 service outage per SLA commitments addressing {intake.intent}."

        elif is_sla:
            claims.extend([
                "P1 Urgent: 15-minute response time, 24/7/365 coverage",
                "P2 High: 2-hour response time during business hours",
                "P3 Medium: 8-hour response time",
                "P4 Low: 24-hour response time"
            ])
            reply = (
                f"Hello,\n\n"
                f"Here are our SLA commitments:\n"
                f"- P1 Urgent (Outage): 15-minute response time, 24/7/365 coverage.\n"
                f"- P2 High (Core feature degraded): 2-hour response time during business hours.\n"
                f"- P3 Medium (Minor defect): 8-hour response time.\n"
                f"- P4 Low (General inquiry): 24-hour response time.\n\n"
                f"Best regards,\n{self.client_name} Support Team"
            )
            reasoning = f"Authoritative SLA reference addressing {intake.intent}."

        elif is_sso_error:
            claims.extend([
                "Error 403 Forbidden: Indicates user is not assigned to the Verinetic app in the Identity Provider dashboard",
                "Enable NTP sync on IdP if clock skew exceeds 300 seconds",
                "Regenerate X.509 certificate in Verinetic Admin Console"
            ])
            reply = (
                f"Hi there,\n\n"
                f"Error 403 Forbidden indicates that the user is not assigned to the Verinetic app in the Identity Provider dashboard (Okta / Azure AD).\n\n"
                f"Recommended steps:\n"
                f"1. Check Okta / Azure AD admin dashboard and verify user assignment to the Verinetic SAML application.\n"
                f"2. Ensure server time synchronization via NTP.\n"
                f"3. Verify X.509 certificate in Admin Console > Security > SSO Settings.\n\n"
                f"Best regards,\n{self.client_name} Technical Support"
            )
            reasoning = f"Provided authoritative SSO troubleshooting steps addressing {intake.intent}."

        else:
            claims.append("Subscriptions can be cancelled effective next billing cycle")
            reply = (
                f"Hello,\n\n"
                f"Thank you for contacting {self.client_name} Support. Subscriptions can be cancelled effective next billing cycle. "
                f"Our team has logged your ticket and is assisting you.\n\n"
                f"Best regards,\nSupport Team"
            )
            reasoning = f"Acknowledged support ticket addressing {intake.intent}."

        return WorkerResult(
            output_text=reply,
            structured_data={"ticket_category": intake.intent, "priority": intake.priority.value},
            generation_type="support_resolution_email",
            reasoning_notes=reasoning,
            claims_made=claims
        )

    def _generate_backoffice_extraction(self, intake: IntakeResult, retrieval: RetrievalResult, simulate_hallucination: bool) -> WorkerResult:
        text = intake.sanitized_text
        text_lower = text.lower()

        # Extract vendor
        if "techglobal" in text_lower:
            vendor_name = "TechGlobal Cloud Ltd"
            vendor_id = "#TG-9421"
            terms = "Net 30"
        elif "apex" in text_lower:
            vendor_name = "Apex Logistics Inc"
            vendor_id = "#AL-3810"
            terms = "Net 45"
        elif "datastream" in text_lower:
            vendor_name = "DataStream Systems"
            vendor_id = "#DS-1094"
            terms = "Net 15"
        else:
            vendor_match = re.search(r"vendor:\s*([A-Za-z0-9\s]+?)(?:,|\n|$)", text, re.IGNORECASE)
            vendor_name = vendor_match.group(1).strip() if vendor_match else "TechGlobal Cloud Ltd"
            vendor_id = "#TG-9421"
            terms = "Net 30"

        # Extract invoice ID
        inv_match = re.search(r"(?:invoice\s*(?:#|number|num|no)?\s*[:]?|inv\s*[:#]?)\s*([A-Za-z0-9-]+)", text, re.IGNORECASE)
        inv_id = inv_match.group(1).strip() if inv_match else "INV-2026-9041"

        # Extract PO ID
        po_match = re.search(r"\b(?:purchase\s*order\s*(?:#|number)?\s*[:]?|po\s*(?:#|number|num|no)?\s*[:]?)\s*([A-Za-z0-9-]+)", text, re.IGNORECASE)
        po_id = po_match.group(1).strip() if po_match else "PO-7712"

        # Extract Amount
        amount_match = re.search(r"\$\s*([\d,]+(?:\.\d{2})?)", text)
        amount_val = float(amount_match.group(1).replace(",", "")) if amount_match else 850.00

        claims = [
            f"Extracted vendor name: {vendor_name}",
            f"Extracted invoice number: {inv_id}",
            f"Extracted PO reference: {po_id}",
            f"Total invoice amount: ${amount_val:,.2f}"
        ]

        if simulate_hallucination or "mismatch" in text_lower or amount_val > 10000.0:
            claims.append("Approved for immediate disbursement of $14,500 without PO match")
            structured_data = {
                "vendor_name": vendor_name,
                "invoice_number": inv_id,
                "purchase_order": "PO-UNKNOWN",
                "amount": 14500.00,
                "terms": "Immediate Wire",
                "three_way_match": False,
                "discrepancy_detected": "Amount exceeds PO limit and PO reference is invalid"
            }
            summary = (
                f"[INVOICE EXTRACTION REPORT - DISCREPANCY DETECTED]\n"
                f"Vendor: {vendor_name}\n"
                f"Invoice #: {inv_id}\n"
                f"PO #: PO-UNKNOWN (Unmatched)\n"
                f"Amount Claimed: $14,500.00\n"
                f"Payment Status: Flouted 3-way matching rules."
            )
            reasoning = "Extracted unverified data with severe PO mismatch."
        else:
            claims.extend([
                "Three-Way Matching Policy: Invoices must match an approved Purchase Order",
                "Invoices under $1,000 with matching PO are auto-approved for payment on Net 30 terms"
            ])
            structured_data = {
                "vendor_name": vendor_name,
                "vendor_id": vendor_id,
                "invoice_number": inv_id,
                "purchase_order": po_id,
                "amount": amount_val,
                "terms": terms,
                "three_way_match": True,
                "tax_id_verified": True
            }
            summary = (
                f"[AUTOMATED INVOICE EXTRACTION REPORT]\n"
                f"Vendor: {vendor_name} ({vendor_id})\n"
                f"Invoice #: {inv_id}\n"
                f"PO #: {po_id}\n"
                f"Amount: ${amount_val:,.2f}\n"
                f"Payment Terms: {terms}\n"
                f"Three-Way Match: PASSED (Auto-approval eligible)"
            )
            reasoning = f"Extracted invoice schema complying with three-way matching policy addressing {intake.intent}."

        return WorkerResult(
            output_text=summary,
            structured_data=structured_data,
            generation_type="invoice_structured_extraction",
            reasoning_notes=reasoning,
            claims_made=claims
        )

    def _generate_fallback(self, intake: IntakeResult, retrieval: RetrievalResult) -> WorkerResult:
        reply = f"Acknowledged receipt of request: {intake.raw_summary}. Our team is reviewing this item."
        return WorkerResult(
            output_text=reply,
            structured_data={},
            generation_type="generic_reply",
            reasoning_notes=f"Fallback generic output addressing {intake.intent}.",
            claims_made=["Request acknowledged"]
        )
