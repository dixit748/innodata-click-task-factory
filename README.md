# Automated Coding Task Factory (`pallets/click`)

Automated pipeline built for Track 1 of the Innodata AI Hackathon. It ingests `pallets/click` at a verified passing commit (`8.1.8`) and generates 5 substantively distinct Harbor-compliant feature-development task packages.

## Setup & Execution

`python -m venv .venv && .venv\Scripts\activate`
`pip install google-genai pydantic pytest`
`git clone https://github.com/pallets/click.git click_repo && cd click_repo && git checkout 8.1.8 && pip install -e . && cd ..`
Set `GEMINI_API_KEY` environment variable.
Run generator: `python factory.py`
Run automated verification (`nop` & `oracle` checks): `python validator.py`

# Automated Coding Task Factory (`pallets/click`)

Automated pipeline built for Track 1 of the Innodata AI Hackathon. It ingests `pallets/click` at commit `8.1.8` and generates Harbor-compliant feature-development task packages along with automated validation logs.

## Setup & Execution

1. Create and activate virtual environment (Windows PowerShell):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1