"""
External email service — Brevo (formerly Sendinblue) transactional API.

The course brief requires at least one external service.  This module
satisfies that requirement by sending real transactional emails via the
Brevo sandbox / free tier.

Setup (one-time):
  1. Create a free account at https://app.brevo.com
  2. Go to SMTP & API → API Keys → Generate a new API key.
  3. Add it to your environment:
       Windows PowerShell:  $env:BREVO_API_KEY = "xkeysib-..."
       Linux / macOS:       export BREVO_API_KEY="xkeysib-..."
  4. Set a verified sender address:
       $env:MAIL_SENDER = "noreply@yourdomain.com"

If BREVO_API_KEY is not set the module falls back to a console log so the
app continues to work during development without credentials.
"""

import os
import logging

logger = logging.getLogger(__name__)

BREVO_API_KEY = os.environ.get("BREVO_API_KEY", "")
MAIL_SENDER   = os.environ.get("MAIL_SENDER", "noreply@usted-lostfound.edu")
MAIL_SENDER_NAME = "USTED Lost & Found"


def _send_via_brevo(to_email: str, to_name: str, subject: str, html_body: str) -> bool:
    """Send one transactional email through the Brevo REST API using the
    official sib-api-v3-sdk.  Returns True on success, False on failure."""
    try:
        import sib_api_v3_sdk
        from sib_api_v3_sdk.rest import ApiException

        configuration = sib_api_v3_sdk.Configuration()
        configuration.api_key["api-key"] = BREVO_API_KEY

        api_instance = sib_api_v3_sdk.TransactionalEmailsApi(
            sib_api_v3_sdk.ApiClient(configuration)
        )
        send_smtp_email = sib_api_v3_sdk.SendSmtpEmail(
            to=[{"email": to_email, "name": to_name}],
            sender={"email": MAIL_SENDER, "name": MAIL_SENDER_NAME},
            subject=subject,
            html_content=html_body,
        )
        api_instance.send_transac_email(send_smtp_email)
        logger.info("Email sent to %s via Brevo: %s", to_email, subject)
        return True
    except Exception as exc:  # noqa: BLE001
        logger.warning("Brevo email failed (%s) — falling back to console log.", exc)
        return False


def send_claim_decision_email(to_email: str, to_name: str,
                               item_title: str, decision: str) -> bool:
    """
    Notify a student that their claim was approved or rejected.
    Called from app.py → review_claim route.
    """
    colour  = "#16a34a" if decision == "approved" else "#dc2626"
    icon    = "✅" if decision == "approved" else "❌"
    subject = f"{icon} Your claim for '{item_title}' was {decision}"

    html_body = f"""
    <div style="font-family:Arial,sans-serif;max-width:560px;margin:auto;">
      <div style="background:#7d1f35;padding:24px 32px;border-radius:12px 12px 0 0;">
        <img src="https://raw.githubusercontent.com/placeholder/usted-logo.png"
             alt="USTED" height="40"
             style="filter:brightness(0) invert(1);display:block;">
      </div>
      <div style="background:#fff;padding:32px;border:1px solid #e8dde0;border-top:none;
                  border-radius:0 0 12px 12px;">
        <h2 style="margin-top:0;color:#1a0a0d;">Hello {to_name},</h2>
        <p style="color:#555;line-height:1.6;">
          Your claim for the item <strong>"{item_title}"</strong> has been reviewed
          by a USTED administrator.
        </p>
        <div style="background:{colour}15;border-left:4px solid {colour};
                    padding:14px 18px;border-radius:8px;margin:20px 0;">
          <strong style="color:{colour};font-size:16px;">
            {icon} Claim {decision.upper()}
          </strong>
        </div>
        <p style="color:#555;line-height:1.6;">
          {"You may now arrange collection of the item with the person who reported it."
           if decision == "approved"
           else "Unfortunately your claim was not approved. You may submit a new claim with more details if you believe this is your item."}
        </p>
        <p style="color:#999;font-size:12px;margin-top:32px;border-top:1px solid #eee;padding-top:16px;">
          USTED Campus Lost &amp; Found System &mdash;
          University of Skills Training and Entrepreneurial Development
        </p>
      </div>
    </div>
    """

    if not BREVO_API_KEY:
        # Sandbox / dev mode: print to console instead of sending
        logger.info(
            "[EMAIL SANDBOX] To: %s <%s> | Subject: %s",
            to_name, to_email, subject,
        )
        print(f"\n[EMAIL SANDBOX]\n  To: {to_name} <{to_email}>\n  Subject: {subject}\n")
        return True

    return _send_via_brevo(to_email, to_name, subject, html_body)


def send_claim_received_email(to_email: str, to_name: str,
                               item_title: str, claimant_name: str) -> bool:
    """
    Notify an item reporter that someone has submitted a claim on their report.
    """
    subject = f"📋 New claim on your report: '{item_title}'"

    html_body = f"""
    <div style="font-family:Arial,sans-serif;max-width:560px;margin:auto;">
      <div style="background:#7d1f35;padding:24px 32px;border-radius:12px 12px 0 0;">
      </div>
      <div style="background:#fff;padding:32px;border:1px solid #e8dde0;border-top:none;
                  border-radius:0 0 12px 12px;">
        <h2 style="margin-top:0;color:#1a0a0d;">Hello {to_name},</h2>
        <p style="color:#555;line-height:1.6;">
          <strong>{claimant_name}</strong> has submitted a claim on your item report
          <strong>"{item_title}"</strong>.
        </p>
        <p style="color:#555;line-height:1.6;">
          An administrator will review the claim. You will be notified of the decision.
        </p>
        <p style="color:#999;font-size:12px;margin-top:32px;border-top:1px solid #eee;padding-top:16px;">
          USTED Campus Lost &amp; Found System
        </p>
      </div>
    </div>
    """

    if not BREVO_API_KEY:
        logger.info("[EMAIL SANDBOX] Claim received notification → %s", to_email)
        print(f"\n[EMAIL SANDBOX]\n  To: {to_name} <{to_email}>\n  Subject: {subject}\n")
        return True

    return _send_via_brevo(to_email, to_name, subject, html_body)
