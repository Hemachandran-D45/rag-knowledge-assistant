"""
seed_data.py — Run this once to populate the knowledge base with sample data.
Usage:  python seed_data.py
"""

import requests

API = "http://localhost:8000"

SAMPLE_KNOWLEDGE = [
    {
        "content": (
            "Error 129 in ClaimWorkBasket occurs when a UI element cannot be found during automated "
            "processing. This typically happens when: (1) the page has not fully loaded before the "
            "script tries to interact with it, (2) the UI element ID has changed due to a recent "
            "deployment, or (3) the session has timed out. "
            "Fix steps: (a) Refresh the page and retry. (b) Clear browser cache and cookies. "
            "(c) Check if a new deployment occurred — restart the service. "
            "(d) If persists, raise a ticket with the exact timestamp and screenshot."
        ),
        "error_code": "129",
        "module": "ClaimWorkBasket",
        "category": "error",
    },
    {
        "content": (
            "SOP — Claim Submission in ClaimWorkBasket: "
            "1. Log in with your credentials. "
            "2. Navigate to Workbasket > New Claim. "
            "3. Select claim type from the dropdown. "
            "4. Enter claimant details: name, policy number, date of loss. "
            "5. Attach supporting documents (PDF, max 10MB each). "
            "6. Click 'Validate' — resolve any red warnings before proceeding. "
            "7. Click 'Submit'. A claim reference number will appear on screen. "
            "8. Acknowledge the submission email sent to the claimant."
        ),
        "module": "ClaimWorkBasket",
        "category": "SOP",
    },
    {
        "content": (
            "Error 404 — Resource not found. In the context of ClaimWorkBasket this usually means "
            "the claim or policy record you're trying to access has been archived or the URL is "
            "malformed. Fix: (1) Search for the claim using the search bar instead of direct URL. "
            "(2) If the record was recently archived, contact the admin team to restore it. "
            "(3) Verify the policy number is entered correctly (no spaces or extra characters)."
        ),
        "error_code": "404",
        "module": "ClaimWorkBasket",
        "category": "error",
    },
    {
        "content": (
            "SOP — Workbasket Assignment Rules: Claims are auto-assigned to handlers based on: "
            "(1) Claim type — motor claims go to the motor team, property to the property team. "
            "(2) Workload balance — the handler with the fewest open claims in the team receives it. "
            "(3) Escalation — if a claim is unattended for 48 hours it escalates to the team lead. "
            "Manual reassignment: open the claim, click 'Reassign', select the handler, add a note."
        ),
        "module": "ClaimWorkBasket",
        "category": "SOP",
    },
    {
        "content": (
            "Error 500 — Internal Server Error. This is a generic server-side failure. "
            "Immediate steps: (1) Wait 2 minutes and retry — transient errors often self-resolve. "
            "(2) Check the system status board for active incidents. "
            "(3) If you were mid-form, do NOT refresh — use the browser back button and try again. "
            "(4) Capture the full error trace from the browser console (F12 > Console) "
            "and submit it via the IT helpdesk portal."
        ),
        "error_code": "500",
        "module": "System",
        "category": "error",
    },
    {
        "content": (
            "Password Reset Guide: If you are locked out after 3 failed login attempts: "
            "(1) Click 'Forgot password' on the login screen. "
            "(2) Enter your registered email address. "
            "(3) Check your inbox for a reset link (valid for 15 minutes). "
            "(4) Choose a password with at least 12 characters, one uppercase, one number, one symbol. "
            "(5) If the email doesn't arrive within 5 minutes, check your spam folder or contact IT."
        ),
        "module": "Auth",
        "category": "guide",
    },
]


def seed():
    print(f"Seeding {len(SAMPLE_KNOWLEDGE)} documents…\n")
    for item in SAMPLE_KNOWLEDGE:
        r = requests.post(f"{API}/add", json=item)
        if r.status_code == 200 and r.json().get("success"):
            label = item.get("error_code") and f"Error {item['error_code']}" or item.get("category", "doc")
            print(f"  ✅ Added: [{item.get('module', '?')}] {label}")
        else:
            print(f"  ❌ Failed: {r.text}")
    print("\nDone. Start asking questions!")


if __name__ == "__main__":
    seed()
