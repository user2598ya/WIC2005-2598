#!/usr/bin/env python3
"""Week 7 lab, Steps 5 and 6: read EVERY device from the lab API, however it misbehaves.

Run it in the client container:
    export LAB_USERNAME=netops LAB_PASSWORD=netops-pass   # in the environment, never in this file
    python3 inventory.py

It writes devices.json and prints how many devices each site has. Two parts are yours to write:
get_page() and get_all(). Look for TODO.
"""
import json
import os
import random
import sys
import time
from collections import Counter

import requests

API = os.environ.get("LAB_API_URL", "http://api:8000")


class Client:
    """A logged-in session with the lab API."""

    def __init__(self):
        self.token = None
        self.requests = 0  # how many HTTP requests this client sent, retries included

    def login(self):
        """Get a fresh token, with the username and password from the environment."""
        try:
            user, password = os.environ["LAB_USERNAME"], os.environ["LAB_PASSWORD"]
        except KeyError:
            sys.exit("Set LAB_USERNAME and LAB_PASSWORD in the environment first.")

        self.requests += 1
        r = requests.post(f"{API}/api/v1/auth/token", json={"username": user, "password": password}, timeout=5)
        r.raise_for_status()
        self.token = r.json()["token"]
        print(f"logged in as {user}")



    def get_page(self, url):
        """GET one URL and return the response once it's a success."""
        if self.token is None:
            self.login()

        failures = 0
        refreshed = False

        while True:
            headers = {"Authorization": f"Bearer {self.token}"}
            self.requests += 1

            try:
                r = requests.get(url, headers=headers, timeout=5)

            except (requests.ConnectionError, requests.Timeout) as e:
                failures += 1

                if failures >= 6:
                    raise RuntimeError("Gave up after 6 connection failures.") from e

                wait = min(2 ** (failures - 1), 8) + random.uniform(0, 0.5)
                print(f"Connection error: retrying in {wait:.1f}s")
                time.sleep(wait)
                continue

            if r.status_code == 401:
                if refreshed:
                    r.raise_for_status()

                print("Token expired: logging in again")
                self.login()
                refreshed = True
                continue

            if r.status_code == 429:
                wait = int(r.headers.get("Retry-After", "1"))
                print(f"Rate limited: waiting {wait}s")
                time.sleep(wait)
                continue

            if r.status_code == 503:
                failures += 1

                if failures >= 6:
                    r.raise_for_status()

                wait = min(2 ** (failures - 1), 8) + random.uniform(0, 0.5)
                print(f"Server unavailable: retrying in {wait:.1f}s")
                time.sleep(wait)
                continue

            r.raise_for_status()
            return r


    def get_all(self, url):
        """Follow the pages from url to the end. Return (all the items, the X-Total-Count header).

        TODO (lab): call get_page() for the first URL, collect its "items", and keep going with
        the response's "next" URL until it's null. Read X-Total-Count from the first response.
        """
        items, total = [], None
        first_page = True

        while url:
            r = self.get_page(url)
            data = r.json()

            if first_page:
                total = r.headers.get("X-Total-Count")
                first_page = False

            items.extend(data["items"])
            url = data.get("next")

        return items, total


def main():
    c = Client()
    devices, total = c.get_all(f"{API}/api/v1/devices?limit=10")
    if not devices:
        sys.exit("get_all() returned no devices: write get_page() and get_all() first (look for TODO).")
    with open("devices.json", "w") as f:
        json.dump(devices, f, indent=2)
    print(f"{len(devices)} devices read (the API says {total}), in {c.requests} requests; saved devices.json")
    for site, n in sorted(Counter(d["site"] for d in devices).items()):
        print(f"  {site}: {n}")
    if total is None or len(devices) != int(total):
        sys.exit("The count doesn't match X-Total-Count: some devices are missing.")


if __name__ == "__main__":
    main()
