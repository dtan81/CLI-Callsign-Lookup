# callsign-lookup

Simple, secure QRZ.com callsign lookup script.

## Features
- Looks up callsign info (name, address, city, state, country)
- Uses QRZ XML API
- Secure credential handling via environment variables (never commits passwords)

## Setup

1. Clone the repo
2. `cp .env.example .env`
3. Edit `.env` and add your real QRZ username/password
4. `pip install -r requirements.txt`

## Usage

```bash
python callsign_lookup.py KI5WTR
# or
python callsign_lookup.py
```

## Security
- `.env` is ignored by git
- Only placeholder values exist in the repo
- Never commit real credentials

## License
MIT (or whatever you want)