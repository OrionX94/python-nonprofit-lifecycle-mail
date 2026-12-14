from src.lifecycle_mail import LifecycleMail, choose_template


def test_positive_donation_selects_receipt_template():
    mail = LifecycleMail(
        kind="donor_receipt",
        to="donor@example.org",
        recipient_name="Sam",
        campaign_name="Winter pantry",
        amount_cents=2500,
    )

    assert choose_template(mail) == "donor_receipt"
