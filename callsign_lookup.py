#!/usr/bin/env python3
"""
Callsign Lookup Script for QRZ.com
Secure version for GitHub / public projects.

SECURITY NOTICE:
- Never commit real QRZ credentials to GitHub.
- Always use environment variables or a local .env file (add .env to .gitignore).
- This file contains only placeholders.

Setup:
1. Copy .env.example to .env
2. Fill in your real QRZ username/password in the .env file only
3. pip install -r requirements.txt (if using the requirements file)
"""

import os
import sys
import argparse
import requests
import xml.etree.ElementTree as ET
from typing import Optional, Dict

# ============================================================
# CREDENTIALS - LOADED FROM ENVIRONMENT (never hardcode!)
# ============================================================
QRZ_USERNAME = os.environ.get("QRZ_USERNAME", "YOUR_QRZ_USERNAME")
QRZ_PASSWORD = os.environ.get("QRZ_PASSWORD", "YOUR_QRZ_PASSWORD")

def get_qrz_session_key(username: str, password: str) -> str:
    """Get a session key from QRZ."""
    if username == "YOUR_QRZ_USERNAME" or password == "YOUR_QRZ_PASSWORD":
        raise ValueError(
            "QRZ credentials not configured. "
            "Set QRZ_USERNAME and QRZ_PASSWORD environment variables "
            "or create a .env file (see .env.example)."
        )

    url = (
        f"https://xmldata.qrz.com/xml/current/"
        f"?username={username};password={password};agent=python-callsign-lookup"
    )
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
    except requests.RequestException as e:\n        raise Exception(f"Network error contacting QRZ: {e}")

    if "<Key>" not in r.text:
        raise Exception("Could not get QRZ session key. Check credentials or XML API access.")

    # Parse session key
    try:
        root = ET.fromstring(r.text)
        key_elem = root.find(".//Key")
        if key_elem is not None and key_elem.text:
            return key_elem.text
    except ET.ParseError:
        pass

    # Fallback to string parsing if XML parse fails
    key = r.text.split("<Key>")[1].split("</Key>")[0]
    return key


def lookup_callsign(callsign: str, session_key: str) -> Optional[Dict[str, str]]:
    """Look up a callsign and return a dict of info."""
    url = f"https://xmldata.qrz.com/xml/current/?s={session_key};callsign={callsign}"
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
    except requests.RequestException as e:\n        print(f"Network error: {e}")
        return None

    if "<Callsign>" not in r.text:
        print("Callsign not found or error in response.")
        return None

    try:
        root = ET.fromstring(r.text)
        callsign_elem = root.find(".//Callsign")
        if callsign_elem is None:
            return None

        def get_text(tag: str, default: str = "N/A") -> str:
            elem = callsign_elem.find(tag)
            return elem.text.strip() if elem is not None and elem.text else default

        name = get_text("name_fmt")
        if name == "N/A":
            fname = get_text("fname", "")
            lname = get_text("name", "")
            name = f"{fname} {lname}".strip() or "N/A"

        return {
            "callsign": callsign,
            "name": name,
            "address": get_text("addr1"),
            "city": get_text("addr2"),   # QRZ uses addr2 for city
            "state": get_text("state"),
            "country": get_text("country"),
        }
    except ET.ParseError:
        print("Failed to parse QRZ response.")
        return None


def main():
    parser = argparse.ArgumentParser(description="QRZ.com callsign lookup")
    parser.add_argument("callsign", nargs="?", help="Callsign to look up (e.g. KI5WTR)")
    args = parser.parse_args()

    if args.callsign:
        callsign = args.callsign.strip().upper()
    else:
        callsign = input("Enter callsign: ").strip().upper()

    try:
        session_key = get_qrz_session_key(QRZ_USERNAME, QRZ_PASSWORD)
    except Exception as e:\n        print(f"Error: {e}")
        sys.exit(1)

    result = lookup_callsign(callsign, session_key)
    if result:
        print(f"\nCallsign : {result['callsign']}")
        print(f"Name     : {result['name']}")
        print(f"Location : {result['city']}, {result['state']}, {result['country']}")
        print(f"Address  : {result['address']}")
    else:
        print("No data found for that callsign.")


if __name__ == "__main__":
    main()
