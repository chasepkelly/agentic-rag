# Fort Wilderness Availability Checker

A framework that polls `disneyworld.disney.go.com` for availability at
**Disney's Fort Wilderness Resort** within a configurable date window and
emails you when a stay opens up. Scheduled via GitHub Actions to run twice
a day.

> **Status:** Framework only. The actual availability lookup
> (`DisneyFortWildernessChecker.check`) is a stub that raises
> `NotImplementedError`. See [Wiring the real check](#wiring-the-real-check)
> below.

## Layout

```
availability_checker/
├── __main__.py     # CLI entry: python -m availability_checker
├── config.py       # YAML config loading
├── checker.py      # AvailabilityChecker base + Disney stub
├── notifier.py     # Console + email notifiers
├── state.py        # Dedupe / cooldown bookkeeping
└── runner.py       # Orchestrator: load config → check → notify
config.example.yaml         # Copy to config.yaml and edit
.github/workflows/
└── check-availability.yml  # 2x/day cron in GitHub Actions
```

## Setup

### 1. Configure your search

```bash
cp config.example.yaml config.yaml
$EDITOR config.yaml
```

Fill in at minimum:
- `search_window.start_date` / `end_date` — the date window you want to monitor
- `notifications.email.smtp_user` / `from_addr` / `to_addrs`

`config.yaml` is gitignored so your email address won't be committed.

### 2. Local dry run

```bash
pip install -r requirements.txt
python -m availability_checker --config config.yaml
```

This will fail with `NotImplementedError` until the checker is wired up
(see below), but it confirms the config loads and the email/state plumbing
is correct.

### 3. GitHub Actions schedule

The workflow at `.github/workflows/check-availability.yml` runs at
**11:00 UTC and 23:00 UTC** (7 AM and 7 PM Eastern). To enable:

1. Push this repo to GitHub.
2. In repo Settings → Secrets and variables → Actions, add:
   - `SMTP_PASSWORD` — your SMTP / app password (for Gmail, an App Password)
3. In repo Settings → Actions, ensure workflows are enabled.

The workflow also has `workflow_dispatch`, so you can trigger a run
manually from the Actions tab to test.

> **Note on state in CI:** the `.state/seen.json` file used for alert
> dedupe is persisted between runs via GitHub Actions cache. Cache
> eviction can occasionally cause a duplicate alert; the `alert_cooldown_hours`
> setting limits the blast radius.

## Wiring the real check

The stub is in `availability_checker/checker.py` —
`DisneyFortWildernessChecker.check()`. Replace the `NotImplementedError`
with a real implementation. Three options, easiest first:

1. **Reverse-engineer the booking AJAX endpoint.** Open the booking flow
   in your browser, watch the Network tab, find the JSON endpoint that
   returns room availability for a date range, and hit it with `requests`.
2. **Headless browser via Playwright.** Robust against UI changes; slower
   and heavier. `pip install playwright && playwright install chromium`.
3. **Third-party API.** There are unofficial Disney availability APIs;
   evaluate ToS before depending on one.

The contract: return a list of `AvailabilityResult` objects (one per
distinct room type / date combo). The runner takes care of dedupe and
notification.

## Configuration reference

See `config.example.yaml` for the full schema with inline comments.

| Key | What it does |
| --- | --- |
| `resort.resort_id` | Disney's internal resort ID. Found by inspecting the booking URL. |
| `search_window.start_date` / `end_date` | The outer date window to scan. |
| `search_window.min_nights` / `max_nights` | Length of stay to consider. |
| `room_types` | Whitelist of room types. Empty = any room at this resort. |
| `alert_cooldown_hours` | Don't re-alert about the same stay more often than this. |
| `notifications.email.*` | SMTP details. Password comes from the env var named in `smtp_password_env`. |
