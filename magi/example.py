"""Submit once, resume polling by ID, or look up a batch of MAGI video tasks."""

import argparse
import json
import os
import time
from urllib.request import Request, urlopen


def post(endpoint, payload):
    token = os.environ["ACEDATACLOUD_API_TOKEN"]
    request = Request(
        f"https://api.acedata.cloud/magi/{endpoint}",
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urlopen(request, timeout=60) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("generate").add_argument("prompt")
    commands.add_parser("wait").add_argument("id")
    commands.add_parser("batch").add_argument("ids", nargs="+")
    args = parser.parse_args()
    if args.action == "generate":
        result = post("videos", {
            "model": "magi-2",
            "prompt": args.prompt,
            "duration": 4,
            "resolution": "1080p",
            "ratio": "16:9",
            "generate_audio": True,
            "async": True,
        })
    elif args.action == "batch":
        if len(args.ids) > 100:
            parser.error("Provide up to 100 task IDs.")
        result = post("tasks", {"action": "retrieve_batch", "ids": args.ids})
    else:
        deadline = time.monotonic() + 900
        while True:
            result = post("tasks", {"action": "retrieve", "id": args.id})
            if not result:
                raise SystemExit(f"Unknown task: {args.id}")
            response = result.get("response") or {}
            if response.get("success") is False:
                raise SystemExit(json.dumps(response.get("error")))
            if response.get("success") is True:
                print(response["data"]["video_url"])
                return
            if time.monotonic() >= deadline:
                raise SystemExit(f"Still pending. Resume with: python3 example.py wait {args.id}")
            time.sleep(10)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
