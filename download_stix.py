"""
download_stix.py
================
Download MITRE ATT&CK Enterprise data (STIX 2.0 bundle) to enterprise-attack.json,
which core/mitre_mapper.py reads for technique names, tactics and descriptions.

The file is ~47 MB, so it is not stored in the repository.

Usage:
  python download_stix.py
  python download_stix.py --url <another enterprise-attack.json URL>
"""

import argparse
import json
import os
import sys
import urllib.request

DEFAULT_URL = "https://raw.githubusercontent.com/mitre/cti/master/enterprise-attack/enterprise-attack.json"
OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "enterprise-attack.json")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--url", default=DEFAULT_URL)
    args = parser.parse_args()

    print(f"Downloading {args.url}")
    tmp = OUTPUT + ".part"
    try:
        urllib.request.urlretrieve(args.url, tmp)
        with open(tmp, encoding="utf-8") as f:
            bundle = json.load(f)
    except Exception as exc:  # network error or invalid JSON
        if os.path.exists(tmp):
            os.remove(tmp)
        print(f"Download failed: {exc}")
        return 1

    techniques = [o for o in bundle.get("objects", []) if o.get("type") == "attack-pattern"]
    if bundle.get("type") != "bundle" or not techniques:
        os.remove(tmp)
        print("Downloaded file is not an ATT&CK STIX bundle; nothing was saved.")
        return 1

    os.replace(tmp, OUTPUT)
    size_mb = os.path.getsize(OUTPUT) / 1e6
    print(f"Saved {OUTPUT} ({size_mb:.1f} MB, {len(techniques)} techniques and sub-techniques)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
