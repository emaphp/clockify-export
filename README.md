# clockify-export

Parse Clockify PDF summary reports and export structured data to the terminal or Excel.

## Features

- Parse Clockify PDF summary reports (summary, projects, descriptions, detailed list)
- Export to XLSX with columns: Project, Description, Time (h), Time (decimal)
- Total row with report date range
- Pretty-print to terminal when no export format is specified

## Requirements

- Python 3.11+
- [uv](https://docs.astral.sh/uv/)

## Installation

```bash
git clone https://github.com/emaphp/clockify-export.git
cd clockify-export
uv sync
```

## Usage

### Pretty-print to terminal

```bash
uv run main.py report.pdf
```

Output:

```
============================================================
SUMMARY
============================================================
  Date Range: 05/01/2026 - 05/31/2026
  Total:      80:29:18
  Billable:   80:29:18
  Amount:     0.00 USD

============================================================
PROJECTS
============================================================
  Subscription Microservice                            68:46:49    85.45%
  VPS Infrastructure                                   11:42:29    14.55%

============================================================
DESCRIPTIONS
============================================================
  Database Migrations                                  09:21:38    11.63%
  ...

============================================================
DETAILED LIST
============================================================
  Subscription Microservice                            68:46:49    0.00 USD
    Database Migrations                                09:21:38    0.00 USD
    ...
```

### Export to XLSX

```bash
uv run main.py report.pdf --xlsx output.xlsx
```

Generates an Excel file with the following columns:

| Project                      | Description                                              | Time (h)  | Time (decimal) |
|------------------------------|----------------------------------------------------------|-----------|-----------------|
| Subscription Microservice    |                                                          | 68:46:49  | 68.78           |
| Subscription Microservice    | Database Migrations                                      | 09:21:38  | 9.36            |
| Subscription Microservice    | [SMC-120] Add RabbitMQ integration                       | 29:43:57  | 29.73           |
| ...                          | ...                                                      | ...       | ...             |
| **Total (05/01/2026 - 05/31/2026)** |                                                   | **80:29:18** | **80.49**    |

Project rows show the project total (Description is empty), while task rows include both the project name and the task description. The last row displays the grand total for the report period.

## License

[MIT](LICENSE)
