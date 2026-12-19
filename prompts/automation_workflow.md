# Automation workflow — pre-dispatch address gate

A copy-paste workflow for Zapier / Make / n8n / a cron job. It stops bad
addresses from reaching the courier, where a failed attempt costs the
outward (and sometimes return) delivery charge.

## Daily batch (spreadsheet → courier)

1. Export today's orders to CSV with at least `order_id,address`.
2. Run:
   ```bash
   python -m bd_address_normalizer batch orders.csv -o checked.csv --report bn
   ```
3. Route by the `grade` column:
   - `courier_ready` → book the parcel with `normalized_address`.
   - `needs_confirmation` → send the customer `question_bn` (or
     `question_en`) on Messenger/WhatsApp; hold the parcel.
   - `not_ready` → call the customer; do not dispatch.
4. When the customer replies, append the reply to the address and
   re-run the check. Dispatch only on `courier_ready`.

## Real-time gate (chat order intake)

```python
from bd_address_normalizer import analyze_address

result = analyze_address(customer_message)
if result.grade != "courier_ready":
    send_message(result.questions_bn[0])   # ask one thing at a time
else:
    create_courier_booking(result.normalized, result.phone)
```

## Weekly quality review

- Track the share of `courier_ready` at intake and the top issue codes.
- A rising `ambiguous_place` or `place_district_mismatch` count means
  your order form should ask district and upazila/thana as separate
  fields.
- Compare failed-delivery rate for gated vs ungated orders before
  claiming savings; report your own measured numbers only.
