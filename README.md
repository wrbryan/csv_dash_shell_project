# CSV Dash Shell (Standalone)

A fully separate, reproducible Dash project that can visualize any CSV file.

## Project Layout

```text
csv_dash_shell_project/
├── app.py
├── setup.sh
├── requirements.txt
├── .gitignore
└── README.md
```

## Reproducible Setup

1. One-command setup:

```bash
./setup.sh
```

2. (Optional) Recreate the virtual environment from scratch:

```bash
./setup.sh --recreate
```

3. Manual setup (if you prefer):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

4. Install pinned dependencies:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## Run

```bash
python app.py --csv path/to/your_file.csv --title "My CSV Dashboard" --port 8050
```

Default command:

```bash
python app.py
```

This defaults to `data/sample.csv`. If you do not have that file, pass `--csv` explicitly.

## Features

- CSV-driven dashboard shell (no heart-project imports)
- Interactive chart switching (histogram, bar, scatter, box)
- Column selectors (x, y, color)
- Data preview table and quick dataset summary cards
