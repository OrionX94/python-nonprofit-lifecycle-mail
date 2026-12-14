import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.infrai_email import InfraiEmail
from src.lifecycle_mail import LifecycleMail, send_lifecycle_mail


recipient = os.environ.get("DEMO_EMAIL_TO")
if not recipient:
    raise SystemExit("DEMO_EMAIL_TO is required")

sent = send_lifecycle_mail(
    LifecycleMail(
        kind="donor_receipt",
        to=recipient,
        recipient_name="Demo donor",
        campaign_name="Community pantry",
        amount_cents=2500,
    ),
    InfraiEmail(),
)
print(f"sent {sent.template}: {sent.message_id}")
