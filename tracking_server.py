# tracking_server.py

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from datetime import datetime
from pathlib import Path
import csv

app = FastAPI()

# CSV file where click events are written
CLICK_LOG = Path("click_log.csv")

# Final destination URL (IterLight site)
DESTINATION_URL = "https://iterlight.com"


@app.get("/t/{ref}")
async def track_and_redirect(ref: str, request: Request):
    """
    Record click + metadata + then redirect user to DESTINATION_URL.

    Example link to use in emails:
        https://<your-deployment-domain>/t/<ref_token>
    """
    CLICK_LOG.parent.mkdir(parents=True, exist_ok=True)
    file_missing = not CLICK_LOG.exists()

    with CLICK_LOG.open("a", newline="") as f:
        writer = csv.writer(f)

        # Write header once, when file is first created
        if file_missing:
            writer.writerow(
                [
                    "ref_token",
                    "timestamp_utc",
                    "ip",
                    "user_agent",
                    "path",
                    "query_string",
                ]
            )

        writer.writerow(
            [
                ref,
                datetime.utcnow().isoformat(),
                request.client.host if request.client else "",
                request.headers.get("user-agent", ""),
                request.url.path,
                str(request.url.query),
            ]
        )

    # Redirect to final destination
    return RedirectResponse(DESTINATION_URL)