#!/usr/bin/env -S uv run
# /// script
# dependencies = ["requests"]
# ///

import json
import sys
import time
from pathlib import Path

import requests

ACTOR_ID = "apimaestro~linkedin-profile-posts"
APIFY_BASE = "https://api.apify.com/v2"
POLL_INTERVAL = 5   # seconds between status checks
MAX_WAIT = 270      # seconds (fits within the 5-minute async timeout)


def main() -> None:
    config = json.loads(Path("../config.json").read_text())
    token = config["apify_api_key"]
    params = json.load(sys.stdin)

    username = params["profile_url"]
    limit = params.get("limit", 10)
    page_number = params.get("page_number", 1)

    headers = {"Content-Type": "application/json"}
    auth = {"token": token}

    # Launch the actor run
    run_resp = requests.post(
        f"{APIFY_BASE}/acts/{ACTOR_ID}/runs",
        params=auth,
        headers=headers,
        json={"username": username, "limit": limit, "page_number": page_number},
        timeout=30,
    )
    run_resp.raise_for_status()
    run_data = run_resp.json()["data"]
    run_id = run_data["id"]
    dataset_id = run_data.get("defaultDatasetId")

    # Poll until the run finishes
    elapsed = 0
    while elapsed < MAX_WAIT:
        time.sleep(POLL_INTERVAL)
        elapsed += POLL_INTERVAL

        status_resp = requests.get(
            f"{APIFY_BASE}/actor-runs/{run_id}",
            params=auth,
            timeout=15,
        )
        status_resp.raise_for_status()
        status = status_resp.json()["data"]["status"]

        if status == "SUCCEEDED":
            break
        if status in ("FAILED", "ABORTED", "TIMED-OUT"):
            print(json.dumps({"error": f"Apify run ended with status: {status}"}))
            sys.exit(1)

    else:
        print(json.dumps({"error": "Timed out waiting for Apify run to complete"}))
        sys.exit(1)

    # Fetch dataset items
    if not dataset_id:
        # Refresh run data to get dataset ID
        run_refresh = requests.get(
            f"{APIFY_BASE}/actor-runs/{run_id}",
            params=auth,
            timeout=15,
        )
        run_refresh.raise_for_status()
        dataset_id = run_refresh.json()["data"]["defaultDatasetId"]

    items_resp = requests.get(
        f"{APIFY_BASE}/datasets/{dataset_id}/items",
        params={**auth, "clean": "true", "format": "json"},
        timeout=30,
    )
    items_resp.raise_for_status()
    posts = items_resp.json()

    # Return only useful fields
    result = []
    for post in posts:
        result.append({
            "text": post.get("text") or post.get("commentary") or "",
            "date": post.get("postedAt") or post.get("date") or "",
            "likes": post.get("likesCount") or post.get("likes") or 0,
            "comments": post.get("commentsCount") or post.get("comments") or 0,
            "reposts": post.get("repostsCount") or post.get("reposts") or 0,
            "url": post.get("url") or post.get("postUrl") or "",
        })

    json.dump({"posts": result, "count": len(result)}, sys.stdout)


main()
