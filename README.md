<p align="center">
  <img src="assets/banner.svg" alt="bd-address-normalizer" width="100%">
</p>

<h1 align="center">bd-address-normalizer</h1>

<p align="center">
  <strong>Catch the bad delivery address before the parcel leaves — Bangla, Banglish, or English.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-MIT-c9a227" alt="License: MIT">
  <img src="https://github.com/abusamet/bd-address-normalizer/actions/workflows/ci.yml/badge.svg" alt="CI">
  <img src="https://img.shields.io/badge/version-0.1.0-13294b" alt="Version 0.1.0">
  <img src="https://img.shields.io/badge/python-3.10%2B-13294b" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/PRs-welcome-c9a227" alt="PRs Welcome">
</p>

## Why This Exists

In Bangladesh F-commerce, wrong or incomplete addresses are among the most
common — and most preventable — causes of failed COD deliveries. Customers
send half an address in chat: *"Kaliganj bazar er pashe"* (beside Kaliganj
bazar). But Kaliganj is an upazila in **four** districts (Gazipur,
Jhenaidah, Lalmonirhat, Satkhira). Mohammadpur is a Dhaka neighborhood and
an upazila in Magura. Savar is in Dhaka district, not Gazipur. Old
spellings (Chittagong, Comilla, Jessore, Barisal, Bogra) still arrive
daily, and Bangla-script addresses with Bangla digits are normal.

Existing open-source Bangladesh address packages are datasets and form
selectors. This library does the missing job at order intake: it reads the
free-text address the customer actually sent, resolves what it safely can,
**refuses to guess the rest**, scores courier-readiness, and returns the
exact confirmation question to ask — in English and Bangla.

## Key Features

- **64 districts, 8 divisions** with old-spelling, Banglish, and
  Bangla-script aliases (`Chittagong` → Chattogram, `ঢাকা` → Dhaka)
- **Ambiguity detection** — Kaliganj/Mohammadpur-style names are flagged
  with candidate districts, never silently guessed
- **Mismatch detection** — "Savar, Gazipur" is caught (Savar is in Dhaka)
- **Structured extraction** — phone (normalized to `+8801…`), house/flat,
  road, sector, block, ward, postal code, landmark; Bangla digits folded
- **Transparent score + grade** — `courier_ready` /
  `needs_confirmation` / `not_ready`, additive points you can audit
- **Ready-to-send questions** in English and Bangla for every issue found
- **CSV batch mode** for the daily dispatch sheet, with EN/BN reports
- **Offline, stdlib-only, zero dependencies** — no API keys, no network,
  customer data never leaves your process
- **Agent-ready** — structured dict/JSON output plus ready-made prompts in
  [`prompts/`](prompts/)

## Architecture

<p align="center">
  <img src="assets/architecture.svg" alt="Architecture" width="100%">
</p>

Free-text address → parse (phone, house, road, landmark) → resolve place
against the 64-district reference data → score and grade → either a
normalized courier-ready address, or the exact question to ask the
customer. Ambiguity is a first-class result, not an error to paper over.

## Quick Start

No installation or dependencies needed — clone and run (Python 3.10+):

```bash
git clone https://github.com/abusamet/bd-address-normalizer.git
cd bd-address-normalizer

python -m bd_address_normalizer demo
python -m bd_address_normalizer check "Flat 4B, House 12, Road 5, Sector 10, Uttara, Dhaka 1230, near Uttara High School, phone 01712345678"
python -m bd_address_normalizer check "Kaliganj bazar er pashe, phone 01812345678"
python -m bd_address_normalizer batch examples/addresses.csv --report bn
python -m bd_address_normalizer districts
```

Output for the ambiguous case:

```text
Grade : not_ready (score 33/100)
Phone : +8801812345678
Place : Kaliganj
District: -
Issues:
  - ambiguous_place: Place name exists in more than one district
  - missing_house_road: No house/holding, flat, road, sector or block detail
Ask the customer:
  ? Kaliganj exists in Gazipur, Jhenaidah, Lalmonirhat, Satkhira. Which district is yours?
```

Use it as a library:

```python
from bd_address_normalizer import analyze_address

result = analyze_address("House 3, Road 2, Savar, Gazipur, phone 01612345678")
print(result.grade)          # needs_confirmation
print(result.issues[0]["code"])  # place_district_mismatch
print(result.questions_bn[0])    # ready to send to the customer
```

Gate dispatch in a script with `--strict` (exit code 1 unless
`courier_ready`), or `--json` for machine-readable output.

## Scoring

| Signal | Points |
|---|---:|
| Valid BD mobile | 25 |
| District stated | 25 (18 if inferred from a unique place) |
| Upazila/thana/area identified | 15 |
| House/holding or flat | 12 |
| Road / sector / block | 10 |
| Landmark | 8 |
| Postal code | 5 |
| Ambiguous place | −15 |
| Place–district mismatch | −20 |
| Vague "ask anyone" directions | −8 |

`courier_ready` needs score ≥ 80 **and** no hard blocker (missing phone,
missing/ambiguous district, or mismatch). Tune by forking `core.py` — the
weights are deliberately in one readable place.

## Agentic Prompts & Automation

- [`prompts/system_agent.md`](prompts/system_agent.md) — system prompt for
  an order-confirmation agent that asks only the questions this library
  returns, one at a time, in the customer's language.
- [`prompts/automation_workflow.md`](prompts/automation_workflow.md) —
  pre-dispatch gate workflow for Zapier/Make/n8n/cron: batch-check the
  dispatch sheet, route by grade, hold parcels that need confirmation.

## Honest Limitations

- The upazila/area map is a **curated subset** (places common in courier
  addresses plus known ambiguous names), not a complete administrative
  database of all ~500 upazilas. Contributions welcome.
- It validates address *completeness and consistency*; it does not verify
  that a house exists, geocode, or check a courier's current coverage list.
  Always book with your courier's own area list.
- Scoring weights are a sensible default, not a measured industry
  standard. Measure your own failed-delivery rate before claiming savings.
- Not available on PyPI yet — install from source (`pip install .` works
  locally).

## Roadmap

- [ ] Full upazila dataset with union/ward data (community-sourced)
- [ ] Courier area-list adapters (bring your own CSV mapping)
- [ ] PyPI release
- [ ] Optional MCP server wrapper for AI agents

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). New places/aliases need a test;
sample data must be obviously fictional — never commit real customer
addresses or phone numbers.

## License

[MIT](LICENSE) © 2026 Abu Samet Ibna Haque
