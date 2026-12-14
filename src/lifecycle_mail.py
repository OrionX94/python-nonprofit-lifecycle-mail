from __future__ import annotations

from dataclasses import dataclass
from html import escape

from .infrai_email import InfraiEmail


@dataclass(frozen=True)
class LifecycleMail:
    kind: str
    to: str
    recipient_name: str
    campaign_name: str
    amount_cents: int = 0


@dataclass(frozen=True)
class SentMail:
    template: str
    message_id: str


def choose_template(mail: LifecycleMail) -> str:
    templates = {"donor_receipt", "volunteer_reminder", "campaign_report"}
    if mail.kind not in templates:
        raise ValueError(f"unsupported lifecycle mail: {mail.kind}")
    if mail.kind == "donor_receipt" and mail.amount_cents <= 0:
        raise ValueError("a donor receipt needs a positive amount")
    return mail.kind


def send_lifecycle_mail(mail: LifecycleMail, client: InfraiEmail | None = None) -> SentMail:
    template = choose_template(mail)
    name = escape(mail.recipient_name)
    campaign = escape(mail.campaign_name)
    if template == "donor_receipt":
        subject = f"Your receipt for {campaign}"
        body = f"<p>Thanks {name}. Your donation was {mail.amount_cents / 100:.2f} USD.</p>"
    elif template == "volunteer_reminder":
        subject = f"Volunteer reminder: {campaign}"
        body = f"<p>Hi {name}, your volunteer shift for {campaign} is coming up.</p>"
    else:
        subject = f"Campaign report: {campaign}"
        body = f"<p>Hi {name}, the latest report for {campaign} is ready.</p>"
    result = (client or InfraiEmail()).send(mail.to, subject, body)
    return SentMail(template=template, message_id=result.message_id)
