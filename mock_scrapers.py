"""Mocked external data sources for the Phase 1 Discovery Engine.

Each function returns the shape of data we expect from the real integration
(Serper, Playwright, Apify) so the orchestration code in main.py can be
validated end-to-end without burning API credits.
"""

from typing import List, Dict


def run_positive_scrape() -> List[Dict[str, str]]:
    """Simulates Google/Reddit search results where peptide merchants
    publicly endorse a processor."""
    return [
        {
            "processor_name": "Apex Payments",
            "url": "https://www.reddit.com/r/peptides/comments/abc123/apex_payments_review/",
            "snippet": (
                "We use Apex Payments for our peptide site, works great. "
                "Been with them 8 months, no holds, next-day funding."
            ),
        },
        {
            "processor_name": "Apex Payments",
            "url": "https://forum.peptidesciences.example/thread/4512",
            "snippet": (
                "Switched to Apex after getting dropped by Stripe. They "
                "board RUO peptide shops directly, underwriting took 6 days."
            ),
        },
        {
            "processor_name": "Horizon Merchant Services",
            "url": "https://www.reddit.com/r/smallbusiness/comments/xyz789/horizon_high_risk/",
            "snippet": (
                "Horizon Merchant Services advertises high-risk peptide "
                "approval on their homepage. YMMV."
            ),
        },
    ]


def run_negative_scrape() -> List[Dict[str, str]]:
    """Simulates forum/complaint-site hits where merchants describe being
    shut down or having funds held by a processor."""
    return [
        {
            "processor_name": "Horizon Merchant Services",
            "url": "https://www.ripoffreport.com/reports/horizon-merchant-services/1029381",
            "snippet": (
                "Horizon Merchant Services held our funds after 90 days of "
                "processing. $42k frozen, no explanation beyond 'reserve review'."
            ),
        },
        {
            "processor_name": "Horizon Merchant Services",
            "url": "https://www.reddit.com/r/peptides/comments/def456/horizon_shutdown/",
            "snippet": (
                "Horizon shut us down 60 days in after they 'discovered' we "
                "sold peptides. They had the MCC on the application."
            ),
        },
        {
            "processor_name": "Apex Payments",
            "url": "https://www.trustpilot.com/review/apexpayments.example",
            "snippet": (
                "Apex raised our reserve from 5% to 15% after a chargeback "
                "spike. Annoying but they communicated before doing it."
            ),
        },
    ]


def reverse_engineer_checkout(target_url: str) -> Dict[str, str]:
    """Simulates a Playwright visit to a competitor's checkout page and
    extraction of the payment gateway domain from the DOM (iframe src,
    form action URLs, JS SDK loads, etc.)."""
    lookup = {
        "https://peptidesciences.example/checkout": {
            "gateway_domain": "nmi.com",
            "evidence": (
                "Found iframe src=https://secure.nmi.com/api/v1/three-step "
                "and form action to gateway.nmi.com on the checkout page."
            ),
            "inferred_processor": "Apex Payments",
        },
        "https://peptidewarehouse.example/cart": {
            "gateway_domain": "usaepay.com",
            "evidence": (
                "Found script src=https://secure.usaepay.com/js/v1/pay.js "
                "loaded on the cart page."
            ),
            "inferred_processor": "Horizon Merchant Services",
        },
    }
    return lookup.get(
        target_url,
        {
            "gateway_domain": "unknown",
            "evidence": f"No recognizable gateway fingerprint found at {target_url}.",
            "inferred_processor": "Unknown",
        },
    )
