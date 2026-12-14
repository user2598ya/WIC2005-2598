
#!/usr/bin/env python3
"""
Week 7 assignment: synchronise the lab API with intent.yaml.

Credentials are read from environment variables.
"""

import argparse
import hashlib
import json
import os
import random
import sys
import time

import requests
import yaml


API = os.environ.get("LAB_API_URL", "http://api:8000")

VLAN_URL = f"{API}/api/v1/vlans"
ACL_URL = f"{API}/api/v1/acl/entries"


class Client:
    """Communicate with the lab API safely."""

    def __init__(self):
        self.token = None
        self.requests = 0

    def login(self):
        """Get a fresh API token from environment credentials."""
        username = os.environ.get("LAB_USERNAME")
        password = os.environ.get("LAB_PASSWORD")

        if not username or not password:
            raise RuntimeError(
                "Set LAB_USERNAME and LAB_PASSWORD first."
            )

        self.requests += 1
        response = requests.post(
            f"{API}/api/v1/auth/token",
            json={
                "username": username,
                "password": password
            },
            timeout=5
        )
        response.raise_for_status()

        self.token = response.json()["token"]
        print(f"Logged in as {username}")

    def request(self, method, path, body=None, headers=None):
        """Send a request with safe retry handling."""

        if method.upper() == "POST":
            if not headers or not headers.get("Idempotency-Key"):
                raise ValueError(
                    "POST requests require an Idempotency-Key."
                )

        if self.token is None:
            self.login()

        failures = 0
        refreshed = False

        while True:
            request_headers = {
                "Authorization": f"Bearer {self.token}"
            }

            if headers:
                request_headers.update(headers)

            self.requests += 1

            try:
                response = requests.request(
                    method,
                    f"{API}{path}",
                    json=body,
                    headers=request_headers,
                    timeout=5
                )

            except (requests.ConnectionError, requests.Timeout) as error:
                failures += 1

                if failures >= 6:
                    raise RuntimeError(
                        f"{method} {path}: too many connection failures"
                    ) from error

                wait = min(2 ** (failures - 1), 8) + random.uniform(0, 0.5)
                print(f"Connection error: retrying in {wait:.1f}s")
                time.sleep(wait)
                continue

            if response.status_code == 401:
                if refreshed:
                    response.raise_for_status()

                print("Token expired: logging in again")
                self.login()
                refreshed = True
                continue

            if response.status_code == 429:
                wait = int(response.headers.get("Retry-After", "1"))
                print(f"Rate limited: waiting {wait}s")
                time.sleep(wait)
                continue

            if response.status_code == 503:
                failures += 1

                if failures >= 6:
                    response.raise_for_status()

                wait = min(2 ** (failures - 1), 8) + random.uniform(0, 0.5)
                print(f"Server unavailable: retrying in {wait:.1f}s")
                time.sleep(wait)
                continue

            response.raise_for_status()
            return response


def get_current_vlans(client):
    """Retrieve all VLANs currently stored in the API."""

    response = client.request("GET", "/api/v1/vlans")
    return response.json()["items"]


def get_current_acl(client):
    """Retrieve all ACL entries currently stored in the API."""

    response = client.request("GET", "/api/v1/acl/entries")
    return response.json()["items"]


def acl_key(entry):
    """Return the configuration fields used to compare ACL entries."""

    return (
        entry["action"],
        entry["src"],
        entry["dst"],
        entry.get("protocol", "any"),
        entry.get("port"),
        entry.get("description", "")
    )


def build_plan(intent, current_vlans, current_acl):
    """Compare desired and current configurations and create a change plan."""

    plan = []

    desired_vlans = {
        vlan["id"]: vlan["name"]
        for vlan in intent["vlans"]
    }

    existing_vlans = {
        vlan["id"]: vlan["name"]
        for vlan in current_vlans
    }

    # Check VLANs that should be created or renamed.
    for vlan_id, name in desired_vlans.items():
        if vlan_id not in existing_vlans:
            plan.append({
                "action": "create_vlan",
                "id": vlan_id,
                "name": name
            })

        elif existing_vlans[vlan_id] != name:
            plan.append({
                "action": "update_vlan",
                "id": vlan_id,
                "name": name
            })

    # Delete VLANs that are not in the intent file.
    # VLAN 1 must always be preserved.
    for vlan_id in existing_vlans:
        if vlan_id != 1 and vlan_id not in desired_vlans:
            plan.append({
                "action": "delete_vlan",
                "id": vlan_id,
                "name": existing_vlans[vlan_id]
            })

    # Match ACL entries by configuration, not API-generated ID.
    unmatched_current = list(current_acl)

    for desired_entry in intent["acl"]:
        desired_key = acl_key(desired_entry)

        match_index = next(
            (
                index
                for index, existing in enumerate(unmatched_current)
                if acl_key(existing) == desired_key
            ),
            None
        )

        if match_index is not None:
            unmatched_current.pop(match_index)

        else:
            plan.append({
                "action": "create_acl",
                "entry": desired_entry
            })

    # Delete existing ACL entries that are not in the intent.
    for existing in unmatched_current:
        plan.append({
            "action": "delete_acl",
            "id": existing["id"],
            "entry": existing
        })

    return plan


def apply_plan(client, plan):
    """Apply all changes in the synchronisation plan."""

    for step in plan:
        action = step["action"]

        if action == "create_vlan":
            vlan_id = step["id"]
            body = {
                "id": vlan_id,
                "name": step["name"]
            }

            print(f"Creating VLAN {vlan_id}: {step['name']}")
            client.request(
                "PUT",
                f"/api/v1/vlans/{vlan_id}",
                body=body
            )

        elif action == "update_vlan":
            vlan_id = step["id"]
            body = {
                "id": vlan_id,
                "name": step["name"]
            }

            print(f"Updating VLAN {vlan_id}: {step['name']}")
            client.request(
                "PUT",
                f"/api/v1/vlans/{vlan_id}",
                body=body
            )

        elif action == "delete_vlan":
            vlan_id = step["id"]

            print(f"Deleting VLAN {vlan_id}")
            try:
                client.request(
                    "DELETE",
                    f"/api/v1/vlans/{vlan_id}"
                )
            except requests.HTTPError as error:
                if error.response is None or error.response.status_code != 404:
                    raise

                print(f"VLAN {vlan_id} was already deleted")

        elif action == "create_acl":
            entry = step["entry"]

            # Stable key based on the desired ACL configuration.
            fingerprint = hashlib.sha256(
                json.dumps(
                    entry,
                    sort_keys=True,
                    separators=(",", ":")
                ).encode("utf-8")
            ).hexdigest()

            key = f"wic2005-2598-{fingerprint}"

            print(f"Creating ACL: {entry['description']}")

            client.request(
                "POST",
                "/api/v1/acl/entries",
                body=entry,
                headers={"Idempotency-Key": key}
            )

        elif action == "delete_acl":
            entry_id = step["id"]

            print(f"Deleting ACL entry {entry_id}")

            try:
                client.request(
                    "DELETE",
                    f"/api/v1/acl/entries/{entry_id}"
                )
            except requests.HTTPError as error:
                if error.response is None or error.response.status_code != 404:
                    raise

                print(f"ACL entry {entry_id} was already deleted")


def load_intent(filename):
    """Read and validate the desired configuration."""

    with open(filename, "r", encoding="utf-8") as file:
        intent = yaml.safe_load(file)

    if not isinstance(intent, dict):
        raise ValueError("Intent file must contain a YAML mapping.")

    if intent.get("student_id_last4") != "2598":
        raise ValueError("Student ID must be 2598.")

    if not isinstance(intent.get("vlans"), list):
        raise ValueError("Intent must contain a VLAN list.")

    if not isinstance(intent.get("acl"), list):
        raise ValueError("Intent must contain an ACL list.")

    if len(intent["vlans"]) < 6:
        raise ValueError("At least 6 VLANs are required.")

    if len(intent["acl"]) < 4:
        raise ValueError("At least 4 ACL entries are required.")

    return intent


def print_plan(plan):
    """Display the changes that synchronisation will make."""

    if not plan:
        print("No changes required. Configuration already matches.")
        return

    print(f"\nPlanned changes: {len(plan)}")

    for step in plan:
        action = step["action"]

        if action in ("create_vlan", "update_vlan"):
            print(
                f"  {action}: VLAN {step['id']} "
                f"name={step['name']}"
            )

        elif action == "delete_vlan":
            print(f"  delete_vlan: VLAN {step['id']}")

        elif action == "create_acl":
            print(
                f"  create_acl: {step['entry']['description']}"
            )

        elif action == "delete_acl":
            print(f"  delete_acl: ACL ID {step['id']}")


def main():
    parser = argparse.ArgumentParser(
        description="Synchronise the lab API with an intent YAML file."
    )

    parser.add_argument(
        "intent_file",
        help="Path to the desired configuration YAML file"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Display planned changes without applying them"
    )

    args = parser.parse_args()

    try:
        intent = load_intent(args.intent_file)

        client = Client()

        print("Reading current API configuration...")

        current_vlans = get_current_vlans(client)
        current_acl = get_current_acl(client)

        plan = build_plan(
            intent,
            current_vlans,
            current_acl
        )

        print_plan(plan)

        if args.dry_run:
            print("\nDRY RUN: No changes were applied.")
            return

        if not plan:
            print("\nConfiguration is already synchronised.")
            return

        print("\nApplying changes...")

        apply_plan(client, plan)

        print("\nVerifying final configuration...")

        final_vlans = get_current_vlans(client)
        final_acl = get_current_acl(client)

        remaining = build_plan(
            intent,
            final_vlans,
            final_acl
        )

        if remaining:
            print_plan(remaining)
            raise RuntimeError(
                "Verification failed: API does not match intent."
            )

        print("\nSUCCESS: API configuration matches intent.yaml.")
        print(f"Total HTTP requests: {client.requests}")

    except (requests.RequestException, RuntimeError, ValueError, OSError) as error:
        sys.exit(f"\nERROR: {error}")


if __name__ == "__main__":
    main()
