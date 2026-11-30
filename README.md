## Features

- Validation of name, email and phone, so junk is rejected before it reaches the database
- Exact-duplicate detection using a SHA-256 fingerprint of the normalized email
- Near-duplicate detection (typos such as "Thandy" vs "Thandi") using a similarity score
- A safety rule that stops two genuinely different people from being merged
- An audit log of every decision, with the reasons
- A CSV loader and a REST API (FastAPI) as ways to submit records

## How it works

Every record passes through the same four checks, cheapest first. The first check that fails decides the verdict.

```mermaid
flowchart TD
    A["Incoming record (API or CSV)"] --> B{"1. Valid?"}
    B -- "no" --> X["FALSE_POSITIVE: rejected"]
    B -- "yes" --> C{"2. Same email already stored?"}
    C -- "yes" --> Y["REDUNDANT: rejected"]
    C -- "no" --> D{"3. Very similar to a stored record?"}
    D -- "yes" --> Z["REDUNDANT_NEAR: rejected"]
    D -- "no" --> E["4. Insert into database: UNIQUE"]
    X --> L[("ingestion_log")]
    Y --> L
    Z --> L
    E --> L
```

| Verdict | Meaning | Stored? |
|---|---|---|
| UNIQUE | Valid and new | Yes |
| REDUNDANT | Same email already stored | No |
| REDUNDANT_NEAR | Similarity of 0.88 or more to a stored record | No |
| FALSE_POSITIVE | Invalid or junk data, such as a fake name or malformed email | No |

Every verdict, including rejections, is written to `ingestion_log` with its reasons.

## Architecture

The code is split into layers. Each layer only talks to the one below it.

| Layer | Files | Job |
|---|---|---|
| Entry points | `api.py`, `loader.py` | Receive records from the API or a CSV file |
| Orchestration | `pipeline.py` | Runs the four checks in order and returns the verdict |
| Checks | `validation.py`, `fingerprint.py`, `duplicates.py`, `near_duplicates.py` | One small function per question |
| Data access | `db.py`, `storage.py`, `audit.py` | Connect, insert, and write the log |
| Storage | PostgreSQL | Records table, log table, unique constraint |

### Design decisions

- **Cheapest check first.** Validation needs no database, the exact check is one lookup, and the near check scans the table, so it runs only for records that survive the first two.
- **The database has the last word.** A unique constraint on the fingerprint blocks duplicates even if two requests arrive at the same moment.
- **Safety rule.** If two records have a different email *and* a different phone, they are treated as different people, however similar the names are.
- **Everything is logged.** Nothing is dropped silently.
