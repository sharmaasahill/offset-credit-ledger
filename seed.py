from __future__ import annotations

import json
import sys
from pathlib import Path

import requests


API_URL = "http://127.0.0.1:8000"


def main() -> None:
	data_path = Path(__file__).parent / "sample_data.json"
	if not data_path.exists():
		print(f"Sample data not found at {data_path}", file=sys.stderr)
		sys.exit(1)

	with data_path.open("r", encoding="utf-8") as f:
		records = json.load(f)

	for record in records:
		resp = requests.post(f"{API_URL}/records", json=record, timeout=10)
		if resp.status_code not in (200, 201):
			print(f"Failed to create record: {record} -> {resp.status_code} {resp.text}")
		else:
			print(f"Created/exists: {resp.json()['id']} ({record['project_name']})")


if __name__ == "__main__":
	main()




