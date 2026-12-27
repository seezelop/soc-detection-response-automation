# Quick Start: Local KQL Detection Lab

Practice detection engineering with Kusto Query Language (KQL) and real, sanitized Windows Security events on your own machine. The lab runs Microsoft Kusto Emulator in Docker, so you do not need an Azure subscription, Microsoft Sentinel workspace, Windows Server VM or Active Directory installation to reproduce these four detection exercises.

## 1. Prerequisites

- Git, Docker Engine with Docker Compose, and Python 3.
- A compatible x86-64 host running Linux (the lab was developed on Kubuntu and its CI runs on Ubuntu). See the [Microsoft Kusto Emulator installation guide](https://learn.microsoft.com/en-us/azure/data-explorer/kusto-emulator-install) for processor and platform requirements.
- At least 4 GB of memory available for the emulator, plus sufficient memory for the host and other applications.
- Internet access for the initial repository clone and container image download.
- Optional: Visual Studio Code with the Microsoft Kusto Explorer extension.

Check that the tools are available:

```bash
git --version
docker info
docker compose version
python3 --version
```

The [Compose configuration](labs/01-detection-engineering/kusto/compose.yaml) pins the emulator image by digest and sets a 4 GB container memory limit. It binds the service to loopback only. It also sets `ACCEPT_EULA=Y`; review the Microsoft emulator license terms before starting it.

## 2. Clone the repository

```bash
git clone https://github.com/seezelop/soc-detection-response-automation.git
cd soc-detection-response-automation
```

Run all subsequent terminal commands from the repository root.

## 3. Start Kusto Emulator

```bash
docker compose -f labs/01-detection-engineering/kusto/compose.yaml up -d
docker compose -f labs/01-detection-engineering/kusto/compose.yaml ps
```

The emulator listens at `http://127.0.0.1:18080` on the host. Its default database is `NetDefaultDB`.

## 4. Initialize and load the dataset

```bash
python3 scripts/build_security_events.py --check
python3 scripts/init_kusto.py
```

The first command verifies the version-controlled CSV against the source XML. The initialization script waits for the emulator, applies the SecurityEvent schema, and ingests the CSV into an empty table.

Expected initialization output includes:

```text
Expected events: 16
Ingested events: 16
[OK] DATASET INGESTION PASSED
[OK] KUSTO LAB INITIALIZATION PASSED
```

The [dataset documentation](labs/01-detection-engineering/datasets/README.md) describes the provenance, anonymization and schema. The dataset consists of selected events from a controlled Active Directory lab, not production data.

Only initialize an empty table. If you previously stopped the container and are resuming it, check the row count first.

## 5. Run your first KQL query

```bash
python3 scripts/kusto_query.py "SecurityEvent | count"
```

The JSON response should contain a single row with the count 16.

Try grouping the records by Windows event ID:

```bash
python3 scripts/kusto_query.py "SecurityEvent | summarize Total=count() by EventID | order by Total desc"
```

Expected counts (the order of tied counts may vary):

| Event ID | Count | Meaning |
|---|---:|---|
| 4625 | 11 | Failed logon |
| 4624 | 2 | Successful logon |
| 4740 | 1 | Account lockout |
| 4728 | 1 | Global security group member added |
| 4729 | 1 | Global security group member removed |

In KQL, the pipe passes the result of one operator to the next. Here, `summarize` groups rows and counts them; `order by` sorts the result.

The query helper returns JSON with column definitions in `Columns` and the corresponding values in `Rows`. For an interactive tabular view, see step 7.

## 6. Execute the detections and regression tests

Run all four automated tests:

```bash
python3 tests/test_kql_detections.py
```

Expected result: four tests run and `OK`.

| Detection | Expected result |
|---|---|
| [DET-001: Password guessing](labs/01-detection-engineering/detections/det-001-brute-force.kql) | One result: five failed logons for finance.user |
| [DET-002: Password spraying](labs/01-detection-engineering/detections/det-002-password-spraying.kql) | One result: three distinct accounts |
| [DET-003: Successful logon after failures](labs/01-detection-engineering/detections/det-003-success-after-failures.kql) | One result: it.user succeeds after two failures |
| [DET-004: Privileged group changes](labs/01-detection-engineering/detections/det-004-privileged-group-change.kql) | Two results: Domain Admins membership addition and removal |

To run a detection individually:

```bash
python3 scripts/kusto_query.py --file labs/01-detection-engineering/detections/det-001-brute-force.kql
```

The [Lab 01 investigation report](labs/01-detection-engineering/README.md) contains the detection hypotheses, evidence, screenshots, MITRE ATT&CK mappings and false-positive considerations. These are lab-specific thresholds, not production-ready alert policies.

## 7. Optional: Explore KQL visually in VS Code

1. Open the repository in Visual Studio Code.
2. Install the Microsoft Kusto Explorer extension from the Extensions view.
3. Open Kusto Explorer and add a connection with the following connection string:

```text
Data Source=http://localhost:18080;Initial Catalog=NetDefaultDB
```

4. Expand the connection, select `NetDefaultDB` as the active database and open a scratch pad.
5. Run the following query using the extension's Run control or F5:

```kql
SecurityEvent
| project TimeGenerated, EventID, TargetUserName, IpAddress
| order by TimeGenerated asc
```

The results should appear as a table. You can then open the detection files and execute their KQL queries using the same database connection.

If the editor reports an unknown table, confirm the selected database and refresh the connection. Check the terminal query in step 5 to distinguish a connection or editor schema issue from missing data.

## 8. Stop, resume or remove the lab

Stop the container when you are finished:

```bash
docker compose -f labs/01-detection-engineering/kusto/compose.yaml stop
```

Resume it using the `up -d` command in step 3. If the table still contains 16 events, skip initialization and continue querying.

To remove the Compose environment:

```bash
docker compose -f labs/01-detection-engineering/kusto/compose.yaml down
```

This removes the container and its locally ingested data. Your version-controlled dataset and detection files remain intact. To recreate the environment, start it again and repeat step 4.

## Troubleshooting

- **Port already in use:** another service may be listening on port 18080. Check `docker ps` and stop only the conflicting lab container if it is yours. The Python query helper expects port 18080.
- **Emulator not ready:** inspect the service logs:

  ```bash
  docker compose -f labs/01-detection-engineering/kusto/compose.yaml logs --tail 100
  ```

- **Table is not empty:** the loader intentionally refuses to ingest duplicate records. If the row count is 16, proceed with the queries and tests. If you need a clean reset, remove and recreate the lab as described in step 8; this discards the container's local data.
- **VS Code cannot connect:** confirm the emulator is running and that the connection uses HTTP, port 18080 and the `NetDefaultDB` database. The terminal helper is an alternative if the graphical client has issues.

## Continuous integration and limitations

The [SOC Baseline Checks workflow](.github/workflows/ci.yml) checks repository documentation and evidence, verifies the dataset, starts Kusto Emulator, initializes the database, runs the four KQL regression tests, and removes the container.

Kusto Emulator is for local development and functional testing. It does not provide authentication, is not a full Microsoft Sentinel environment, and is not intended for production or performance testing. Do not expose the emulator to external networks. Validation against a live Microsoft Sentinel workspace remains pending.

Read more: [Microsoft Kusto Emulator overview](https://learn.microsoft.com/en-us/azure/data-explorer/kusto-emulator-overview).
