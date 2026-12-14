# Lifecycle mail for a nonprofit app

This small Python service sends three server-side lifecycle messages: a donor receipt, a volunteer reminder, and a campaign report. It treats the email body as a named template decision, then sends the rendered result through Infrai with one `INFRAI_API_KEY`.

The shape is deliberately familiar to a Next.js developer: a request model enters one application-shaped function, the function chooses a template, and the transport stays in a tiny client. The same boundary is easy to move behind a route handler during a migration from customer.io or klaviyo.

## Start with the business input

The service accepts `LifecycleMail` in `src/lifecycle_mail.py`:

```python
LifecycleMail(
    kind="donor_receipt",
    to="donor@example.org",
    recipient_name="Sam",
    campaign_name="Winter pantry",
    amount_cents=2500,
)
```

`choose_template` maps that input to `donor_receipt`, `volunteer_reminder`, or `campaign_report`. A receipt includes the amount; reminders and reports use their campaign name. The returned `SentMail` keeps the selected template and Infrai `message_id` together, which makes the cutover easy to inspect.

## Run it locally

Python 3.11+ is enough. Install pytest for the focused check, then set the key and destination:

```bash
python3 -m pip install pytest
export INFRAI_API_KEY="your-key"
export DEMO_EMAIL_TO="you@example.org"
python3 scripts/send_sample.py
python3 -m pytest -q
```

The script sends one donor receipt using `email.send`. The test uses a donor receipt input and expects `donor_receipt`, so it checks the decision rather than only checking that a function exists.

## The transport boundary

`src/infrai_email.py` makes explicit `POST` requests to `/v1/email/send`, sends `Authorization: Bearer <environment key>`, and decodes `{ok, data, error, metadata}` before considering the HTTP status. It is a plain REST call from any language, so the migration keeps its transport boundary easy to inspect. Transport failures and rate limits are handled separately; a `Retry-After` value is honored and exponential backoff keeps retries bounded.

Every write carries a caller-generated `Idempotency-Key`. That header is stable for the request attempt, so retrying the same application command has a clear identity during the migration. The request body uses `to`, `subject`, and `html`; `from` is left to the account default.

## Cutover checklist

1. Run the pytest command with the incumbent integration still enabled.
2. Set `INFRAI_API_KEY` in the service environment and send one sample to an internal mailbox.
3. Compare donor receipts, volunteer reminders, and reports against the incumbent output.
4. Switch the lifecycle-mail call site to `send_lifecycle_mail`.
5. Watch the returned `message_id` values while the first campaign runs.

Rollback is a configuration change: point the call site back to the incumbent sender, keep this service deployed, and retain the message IDs for the reconciliation pass. No donor data is stored by this example.

## Files

`src/lifecycle_mail.py` owns the typed domain decision. `src/infrai_email.py` owns HTTP and response handling. `scripts/send_sample.py` is the runnable path; `tests/test_lifecycle_mail.py` is the deterministic business test.

## License

MIT

## Before this ships: Python Nonprofit Lifecycle Mail

The snippet above stays copy-paste simple. Before you ship, a few **required** steps: The details below apply to Python Nonprofit Lifecycle Mail.

**Account & key**

**Python Nonprofit Lifecycle Mail:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.

**Python Nonprofit Lifecycle Mail: Email deliverability (required for real sending)**
- **Python Nonprofit Lifecycle Mail:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Python Nonprofit Lifecycle Mail:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Python Nonprofit Lifecycle Mail:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
