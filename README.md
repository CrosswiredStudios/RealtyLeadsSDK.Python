# RealtyLeads Python SDK

A typed, customer-facing Python SDK for the [RealtyLeads](https://realtyleads.ai) API. Access verified inheritance leads, regional data, exports, and subscription information using your API key.

## Installation

```bash
pip install realtyleads
```

Or from source:

```bash
git clone https://github.com/CrosswiredStudios/RealtyLeadsSDK.Python.git
cd RealtyLeadsSDK.Python
pip install -e ".[dev]"
```

## Quick Start

```python
import os
from realtyleads import RealtyLeads

# Authenticate using environment variable or explicit key
client = RealtyLeads(api_key=os.environ["REALTYLEADS_API_KEY"])

# List leads for Texas
leads = client.leads.list(state_id="TX", page_size=25)
for lead in leads.items:
    print(lead.owner_name, lead.address_line_1, lead.score)

# Iterate over all pages automatically
for lead in client.leads.iter_all(page_size=100):
    print(lead.id, lead.status)
```

## Async Support

```python
import asyncio
from realtyleads import AsyncRealtyLeads

async def main():
    async with AsyncRealtyLeads() as client:
        leads = await client.leads.list(page_size=50)
        for lead in leads.items:
            print(lead.owner_name, lead.city_name)

asyncio.run(main())
```

## Features (v0.1)

- **Authentication** via API key (`X-Api-Key` header).
- **Error handling** with typed exceptions (`RealtyLeadsAuthError`, `RealtyLeadsRateLimitError`, etc.).
- **Rate-limit awareness** - parses `Retry-After`, `X-RateLimit-*` headers.
- **Lead resources** - list, detail, stats, CRM actions (status, archive, notes, tags).
- **Region lookup** - states, counties, cities, FIPS codes, search.
- **Exports** - create, list, download CSV exports with streaming support.
- **Subscriptions** - list subscriptions, available states, seat info.

## Configuration

| Environment Variable | Description | Default |
|---|---|---|
| `REALTYLEADS_API_KEY` | Your API key (prefixed `hlk_live_`) | *(required)* |
| `REALTYLEADS_BASE_URL` | API base URL | `https://realtyleads.ai` |

## Examples

### List leads with filters

```python
leads = client.leads.list(
    state_id="TX",
    county_id="48201",  # Harris County FIPS
    status="available",
    min_score=75,
    page_size=50,
)
print(f"Total: {leads.total_count}")
```

### Get lead detail with heirs

```python
detail = client.leads.get(lead_id="...")
print(detail.owner_name, detail.date_of_death)
for heir in detail.living_heirs:
    print(f"  Heir: {heir.full_name} ({heir.relationship})")
```

### Update lead status

```python
client.leads.update_status(lead_id="...", status="in_contract", reason="Called, interested.")
```

### Add a note to a lead

```python
client.leads.notes.create(lead_id="...", content="Follow up next week.")
```

### Export leads to CSV

```python
job = client.exports.create(export_type="Realty")
client.exports.wait(job.id)  # blocks until complete
client.exports.download(job.id, path="leads.csv")
```

### Lookup regions

```python
states = client.regions.states()
tx = client.regions.state("TX")
counties = client.regions.counties("TX")
results = client.regions.search("Houston", type="city")
fips_info = client.regions.lookup_fips("48201")
```

### Check subscriptions

```python
subs = client.subscriptions.list()
available = client.subscriptions.available_states()
seats = client.subscriptions.seats()
```

## Error Handling

```python
from realtyleads import (
    RealtyLeadsError,
    RealtyLeadsAuthError,
    RealtyLeadsRateLimitError,
)

try:
    leads = client.leads.list(page_size=100)
except RealtyLeadsAuthError as e:
    print(f"Authentication failed: {e}")
except RealtyLeadsRateLimitError as e:
    print(f"Rate limited. Retry after {e.retry_after}s")
except RealtyLeadsError as e:
    print(f"API error: {e}")
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Lint
ruff check src/realtyleads

# Type-check
mypy src/realtyleads

# Build distribution files and validate metadata
python -m build
python -m twine check dist/*
```

## License

Apache-2.0
