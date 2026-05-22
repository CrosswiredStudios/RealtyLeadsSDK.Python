"""
RealtyLeads Python SDK - Comprehensive Read-Only Demo
========================================================

Exercises every core read-only endpoint across all SDK resources
(leads, regions, subscriptions, exports) against the production API.

Usage:
    pip install -e ".[dev]"  # run from the repository root
    python examples/demo.py

Or with env vars (no prompts):
    REALTYLEADS_API_KEY=hlk_live_... python examples/demo.py
"""

from __future__ import annotations

import os
import sys
from datetime import datetime, timezone
from typing import Any

# ---------------------------------------------------------------------------
# Quick install check
# ---------------------------------------------------------------------------
try:
    from realtyleads import RealtyLeads, RealtyLeadsError
except ImportError:
    print("ERROR: realtyleads package not found.")
    print('Run from the repository root:  pip install -e ".[dev]"')
    sys.exit(1)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
API_KEY = os.environ.get("REALTYLEADS_API_KEY", "")
BASE_URL = os.environ.get("REALTYLEADS_BASE_URL", "https://realtyleads.ai")


# ---------------------------------------------------------------------------
# Test tracking
# ---------------------------------------------------------------------------
class TestTracker:
    """Simple pass/fail tracker with summary reporting."""

    def __init__(self) -> None:
        self.results: list[tuple[str, str, str]] = []  # (name, status, detail)

    def pass_(self, name: str, detail: str = "") -> None:
        self.results.append((name, "PASS", detail))

    def fail(self, name: str, detail: str = "") -> None:
        self.results.append((name, "FAIL", detail))

    def skip(self, name: str, detail: str = "") -> None:
        self.results.append((name, "SKIP", detail))

    def summary(self) -> None:
        total = len(self.results)
        passed = sum(1 for _, s, _ in self.results if s == "PASS")
        failed = sum(1 for _, s, _ in self.results if s == "FAIL")
        skipped = sum(1 for _, s, _ in self.results if s == "SKIP")

        sep = "=" * 60
        print(f"\n{sep}")
        print("  SUMMARY")
        print(sep)
        print(f"  Total:   {total}")
        print(f"  Passed:  {passed}")
        print(f"  Failed:  {failed}")
        print(f"  Skipped: {skipped}")

        if failed:
            print("\n  Failures:")
            for name, status, detail in self.results:
                if status == "FAIL":
                    print(f"    - {name}: {detail}")

        elapsed = (datetime.now(timezone.utc) - self._start).total_seconds()
        print(f"\n  Completed in {elapsed:.1f}s")
        print(sep)

    def start(self) -> None:
        self._start = datetime.now(timezone.utc)


tracker = TestTracker()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def run_test(tracker: TestTracker, name: str, fn: Any) -> Any | None:
    """Run a test function, track pass/fail, return result on success."""
    try:
        result = fn()
        tracker.pass_(name, str(result) if not isinstance(result, str) else result)
        return result
    except RealtyLeadsError as exc:
        tracker.fail(name, str(exc))
        return None
    except Exception as exc:
        tracker.fail(name, f"{type(exc).__name__}: {exc}")
        return None


def run_test_with_result(tracker: TestTracker, name: str, fn: Any, detail_fn: Any = None) -> Any | None:
    """Run a test, call detail_fn(result) for the detail string on success."""
    try:
        result = fn()
        detail = detail_fn(result) if detail_fn else f"OK ({type(result).__name__})"
        tracker.pass_(name, detail)
        return result
    except RealtyLeadsError as exc:
        tracker.fail(name, str(exc))
        return None
    except Exception as exc:
        tracker.fail(name, f"{type(exc).__name__}: {exc}")
        return None


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    # Prompt for API key if not provided via env var
    if not API_KEY:
        api_key_input = input("Enter your API key (hlk_live_...): ").strip()
        if not api_key_input:
            print("No API key provided. Exiting.")
            sys.exit(1)
        client = RealtyLeads(api_key=api_key_input, base_url=BASE_URL)
    else:
        client = RealtyLeads(base_url=BASE_URL)

    tracker.start()
    sep = "=" * 60

    # ==================================================================
    # LEADS RESOURCE
    # ==================================================================
    print(f"\n{sep}")
    print("  LEADS RESOURCE")
    print(sep)

    # 1. Stats
    stats = run_test_with_result(
        tracker, "leads.stats()",
        lambda: client.leads.stats(),
        lambda s: f"total={s.total}, available={s.available}, in_contract={s.in_contract}, "
                  f"completed={s.completed}, bad_contact={s.bad_contact}, denied={s.denied}, "
                  f"cities_owned={s.cities_owned}",
    )
    if stats:
        print(f"  Total: {stats.total} | Available: {stats.available} | In Contract: {stats.in_contract}")
        print(f"  Completed: {stats.completed} | Bad Contact: {stats.bad_contact} | Denied: {stats.denied}")
        print(f"  Cities Owned: {stats.cities_owned}")

    # 2. List (basic)
    leads_page = run_test_with_result(
        tracker, "leads.list(page_size=5)",
        lambda: client.leads.list(page_size=5),
        lambda p: f"{len(p.items)} items, total={p.total_count}",
    )
    if leads_page and leads_page.items:
        print(f"  First 5 leads (of {leads_page.total_count} total):")
        for lead in leads_page.items:
            print(f"    - {lead.owner_name} | {lead.city_name}, {lead.state_code} | Score: {lead.score}")

    # 3. List with status filter
    leads_available = run_test_with_result(
        tracker, "leads.list(status='available')",
        lambda: client.leads.list(status="available", page_size=3),
        lambda p: f"{len(p.items)} available leads",
    )
    if leads_available:
        print(f"  Available leads: {len(leads_available.items)}")

    # 4. List with min_score filter
    leads_scored = run_test_with_result(
        tracker, "leads.list(min_score=75)",
        lambda: client.leads.list(min_score=75, page_size=3),
        lambda p: f"{len(p.items)} leads with score >= 75",
    )
    if leads_scored:
        print(f"  High-score leads (>=75): {len(leads_scored.items)}")

    # 5. List with city filter
    leads_city = run_test_with_result(
        tracker, "leads.list(city='Houston')",
        lambda: client.leads.list(city="Houston", page_size=3),
        lambda p: f"{len(p.items)} leads in Houston",
    )
    if leads_city:
        print(f"  Houston leads: {len(leads_city.items)}")

    # 6. List with search
    leads_search = run_test_with_result(
        tracker, "leads.list(search='Smith')",
        lambda: client.leads.list(search="Smith", page_size=3),
        lambda p: f"{len(p.items)} leads matching 'Smith'",
    )
    if leads_search:
        print(f"  'Smith' search results: {len(leads_search.items)}")

    # 7. Get lead detail (use first lead from basic list)
    sample_lead_id: str | None = None
    if leads_page and leads_page.items and leads_page.items[0].id:
        sample_lead_id = str(leads_page.items[0].id)
        lead_detail = run_test_with_result(
            tracker, "leads.get(lead_id)",
            lambda: client.leads.get(sample_lead_id),  # type: ignore[arg-type]
            lambda d: f"{d.owner_name}, {len(d.living_heirs)} heirs, {len(d.notes)} notes",
        )
        if lead_detail:
            print(f"  Detail: {lead_detail.owner_name} | "
                  f"Heirs: {len(lead_detail.living_heirs)} | "
                  f"Notes: {len(lead_detail.notes)} | "
                  f"Status: {lead_detail.status}")
            if lead_detail.living_heirs:
                print("  Heirs:")
                for heir in lead_detail.living_heirs[:3]:
                    print(f"    - {heir.full_name} ({heir.relationship})")
    else:
        tracker.skip("leads.get(lead_id)", "no leads available to fetch detail for")

    # 8. Lead history
    if sample_lead_id:
        history = run_test_with_result(
            tracker, "leads.history(lead_id)",
            lambda: client.leads.history(sample_lead_id),  # type: ignore[arg-type]
            lambda h: f"{len(h)} status changes",
        )
        if history:
            print(f"  Status history: {len(history)} entries")
            for entry in history[:3]:
                print(f"    - {entry.old_status} -> {entry.new_status} ({entry.changed_at})")
    else:
        tracker.skip("leads.history(lead_id)", "no leads available")

    # 9. Tag suggestions
    tags = run_test_with_result(
        tracker, "leads.tags_suggestions(limit=5)",
        lambda: client.leads.tags_suggestions(limit=5),
        lambda t: f"{len(t)} suggestions",
    )
    if tags:
        print(f"  Tag suggestions ({len(tags)}):")
        for tag in tags[:5]:
            print(f"    - {tag.name} (usage: {tag.usage_count})")

    # ==================================================================
    # REGIONS RESOURCE
    # ==================================================================
    print(f"\n{sep}")
    print("  REGIONS RESOURCE")
    print(sep)

    # 10. States
    states = run_test_with_result(
        tracker, "regions.states(active_only=True)",
        lambda: client.regions.states(active_only=True),
        lambda s: f"{len(s)} states",
    )
    if states:
        print(f"  Active states: {len(states)}")
        for st in states[:5]:
            print(f"    - {st.abbreviation}: {st.name} (leads: {st.verified_leads_count})")

    # 11. State by abbreviation
    tx_state = run_test_with_result(
        tracker, "regions.state('TX')",
        lambda: client.regions.state("TX"),
        lambda s: f"{s.name} (leads: {s.verified_leads_count})" if s else "None",
    )
    if tx_state:
        print(f"  Texas: {tx_state.name} | FIPS: {tx_state.fips_code} | "
              f"Leads: {tx_state.verified_leads_count}")

    # 12. State lookup (lightweight)
    state_lookup = run_test_with_result(
        tracker, "regions.state_lookup(active_only=True)",
        lambda: client.regions.state_lookup(active_only=True),
        lambda s: f"{len(s)} states",
    )
    if state_lookup:
        print(f"  State lookup: {len(state_lookup)} states")

    # 13. Counties in Texas
    counties = run_test_with_result(
        tracker, "regions.counties('TX')",
        lambda: client.regions.counties("TX", active_only=True),
        lambda c: f"{len(c)} counties",
    )
    if counties:
        print(f"  Texas counties: {len(counties)}")
        for c in counties[:5]:
            print(f"    - {c.name} (FIPS: {c.fips_code}, leads: {c.verified_leads_count})")

    # 14. County lookup (lightweight)
    county_lookup = run_test_with_result(
        tracker, "regions.county_lookup('TX')",
        lambda: client.regions.county_lookup("TX", active_only=True),
        lambda c: f"{len(c)} counties",
    )
    if county_lookup:
        print(f"  County lookup (TX): {len(county_lookup)} counties")

    # 15. Cities in first county
    sample_county_id: str | None = None
    if counties and counties:
        first_county = counties[0]
        if first_county.id:
            sample_county_id = str(first_county.id)
            cities = run_test_with_result(
                tracker, "regions.cities(county_id)",
                lambda: client.regions.cities(sample_county_id),  # type: ignore[arg-type]
                lambda ci: f"{len(ci)} cities in {first_county.name}",
            )
            if cities:
                print(f"  Cities in {first_county.name}: {len(cities)}")
                for city in cities[:5]:
                    print(f"    - {city.name} (leads: {city.verified_leads_count})")
        else:
            tracker.skip("regions.cities(county_id)", "county has no ID")
    else:
        tracker.skip("regions.cities(county_id)", "no counties available")

    # 16. City lookup (lightweight)
    if sample_county_id:
        city_lookup = run_test_with_result(
            tracker, "regions.city_lookup(county_id)",
            lambda: client.regions.city_lookup(sample_county_id),  # type: ignore[arg-type]
            lambda ci: f"{len(ci)} cities",
        )
        if city_lookup:
            print(f"  City lookup: {len(city_lookup)} cities")
    else:
        tracker.skip("regions.city_lookup(county_id)", "no county ID available")

    # 17. Region search
    search_result = run_test_with_result(
        tracker, "regions.search('Houston')",
        lambda: client.regions.search(query="Houston", type="all", limit=5),
        lambda r: f"states={len(r.states)}, counties={len(r.counties)}, cities={len(r.cities)}",
    )
    if search_result:
        print(f"  Search 'Houston': {len(search_result.states)} states, "
              f"{len(search_result.counties)} counties, {len(search_result.cities)} cities")

    # 18. FIPS lookup (2-digit state)
    fips_state = run_test_with_result(
        tracker, "regions.lookup_fips('48')",
        lambda: client.regions.lookup_fips("48"),
        lambda r: f"state={r.state.name if r.state else 'None'}" if r else "None",
    )
    if fips_state:
        state_name = fips_state.state.name if fips_state.state else "N/A"
        print(f"  FIPS 48 -> {state_name}")

    # 19. FIPS lookup (5-digit county)
    fips_county = run_test_with_result(
        tracker, "regions.lookup_fips('48201')",
        lambda: client.regions.lookup_fips("48201"),
        lambda r: f"county={r.county.name if r.county else 'None'}, "
                  f"state={r.state.name if r.state else 'None'}" if r else "None",
    )
    if fips_county:
        county_name = fips_county.county.name if fips_county.county else "N/A"
        state_name = fips_county.state.name if fips_county.state else "N/A"
        print(f"  FIPS 48201 -> {county_name}, {state_name}")

    # 20. Region stats
    region_stats = run_test_with_result(
        tracker, "regions.stats()",
        lambda: client.regions.stats(),
        lambda s: f"states={s.total_states}, counties={s.total_counties}, cities={s.total_cities}",
    )
    if region_stats:
        print(f"  Region stats: {region_stats.total_states} states, "
              f"{region_stats.total_counties} counties, {region_stats.total_cities} cities")

    # ==================================================================
    # SUBSCRIPTIONS RESOURCE
    # ==================================================================
    print(f"\n{sep}")
    print("  SUBSCRIPTIONS RESOURCE")
    print(sep)

    # 21. Subscriptions list
    subs = run_test_with_result(
        tracker, "subscriptions.list()",
        lambda: client.subscriptions.list(),
        lambda s: f"{len(s)} subscriptions",
    )
    if subs:
        if subs:
            print(f"  Subscriptions ({len(subs)}):")
            for sub in subs:
                status_label = sub.status.value if hasattr(sub.status, "value") else sub.status
                plan_label = sub.plan.value if hasattr(sub.plan, "value") else sub.plan
                print(f"    - {sub.state_name}: {plan_label} ({status_label})")
        else:
            print("  No subscriptions.")

    # 22. Available states
    avail_states = run_test_with_result(
        tracker, "subscriptions.available_states()",
        lambda: client.subscriptions.available_states(),
        lambda s: f"{len(s)} available states",
    )
    if avail_states:
        print(f"  Available states: {len(avail_states)}")
        for st in avail_states[:5]:
            sub_status = "subscribed" if st.is_subscribed else "not subscribed"
            print(f"    - {st.abbreviation}: {st.name} ({st.verified_leads_count} leads, {sub_status})")

    # 23. Seats
    seats = run_test_with_result(
        tracker, "subscriptions.seats()",
        lambda: client.subscriptions.seats(),
        lambda s: f"total={s.total_seats}, used={s.used_seats}, "
                  f"available={s.available_seats}, max={s.max_seats}",
    )
    if seats:
        print(f"  Seats: {seats.used_seats}/{seats.total_seats} used, "
              f"{seats.available_seats} available (max: {seats.max_seats})")

    # ==================================================================
    # EXPORTS RESOURCE
    # ==================================================================
    print(f"\n{sep}")
    print("  EXPORTS RESOURCE")
    print(sep)

    # 24. Export jobs list
    exports = run_test_with_result(
        tracker, "exports.list()",
        lambda: client.exports.list(),
        lambda e: f"{len(e)} export jobs",
    )
    if exports:
        if exports:
            print(f"  Export jobs ({len(exports)}):")
            for exp in exports[:5]:
                status_label = exp.status.value if hasattr(exp.status, "value") else exp.status
                print(f"    - [{exp.id}] {exp.export_type}: {status_label} "
                      f"({exp.total_rows} rows, created: {exp.created_at})")
        else:
            print("  No export jobs.")

    # ==================================================================
    # Summary
    # ==================================================================
    tracker.summary()


if __name__ == "__main__":
    main()
