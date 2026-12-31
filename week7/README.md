# Week 07: API Fundamentals

## Wrap Up

### Question 1
**What does `docker network inspect apilab` show, and how is it built from Week 6's building blocks?**

The docker network inspect apilab command shows the details of the Docker network named apilab, such as its network driver, subnet, gateway and connected containers. In this lab, the API and client containers are connected to the same bridge network, allowing them to communicate using container names, such as http://api:8000, instead of IP addresses. This is built using Week 6 concepts by creating containers from Docker images and connecting them through a user-defined bridge network.

### Question 2
**For each status code in Step 2, what should a client do next — and which of them should it never retry?**

- 400: Correct the malformed request before sending it again.
- 401: Obtain a new authentication token and retry.
- 403: Stop because the user does not have permission.
- 404: Check whether the requested resource exists.
- 405: Use the correct HTTP method.
- 409: Check the existing resource and resolve the conflict.
- 422: Correct the invalid data before retrying.
- 429: Wait according to the Retry-After header before retrying.

The client should not retry 400, 403, 405 and 422 without correcting the problem first because repeating the same request will produce the same error.

### Question 3
**Why did retry_naive.py create duplicates, and how exactly does your fix prevent them? Why must the Idempotency-Key be chosen once, before the first attempt?**

The retry_naive.py script created duplicate ACL entries because it sent the POST request again when the first response was lost, even though the server had already processed the request. I fixed this by adding an Idempotency-Key to the request and reusing the same key for every retry. The key must be chosen before the first attempt so the server can recognise repeated requests as the same operation and return the original result instead of creating another entry.

### Question 4
**How many requests did inventory.py send to read your devices, and why more than the number of pages?**

The inventory.py script sent 36 requests to retrieve all 298 devices during the normal test. The number was higher than the number of pages because the script also needed to send an authentication request to obtain an access token. It also handled additional requests when dealing with authentication errors, rate limits and temporary server errors.

### Question 5
**What did you find in the OpenAPI document that you'd never have guessed?**

One interesting finding was that the device API uses an opaque cursor for pagination instead of normal page numbers. The API also supports filtering devices by site using the site parameter, with specific allowed site values. Another useful feature was the optional Idempotency-Key for creating ACL entries, which prevents duplicate entries when the same request is repeated.

## E4 - Explain It

### Question 1
**How does sync.py decide what to change? Walk through one VLAN that was created, one that was renamed or deleted, and one ACL entry.**

The sync.py script decides what to change by comparing the current VLAN and ACL configurations from the API with the desired configurations in intent.yaml. It creates missing VLANs, updates VLANs with different names and deletes VLANs that are not included in the intent file, except VLAN 1. 

For example, VLAN 30 was created because it was missing from the API, while VLAN 99 was deleted because it was not included in the desired configuration. For ACL entries, the script compares their configurations instead of their API-generated IDs. For example, it creates the guests-no-ssh entry to deny SSH traffic from the guest network to the server network.

### Question 2
**For each kind of request your script sends, why is it safe to retry — or why doesn't your script retry it?**

GET requests can be repeated because they only retrieve information without changing the API data. For PUT requests, retrying the same VLAN configuration is safe because PUT updates or creates the resource without producing duplicates. DELETE requests can also be repeated since deleting a resource that no longer exists will not affect the final configuration.

However, POST requests need extra protection because sending the same request multiple times may create duplicate ACL entries. My script uses an Idempotency-Keyto make sure repeated POST requests are recognised as the same operation. It also limits the number of retries for temporary problems such as connection errors, timeouts, 401, 429 and 503 responses. For permanent errors such as 400, 403, 405 and 422, the script stops retrying because the request or permission problem must be fixed first.

### Question 3
**VLANs have PUT; ACL entries only have POST. How did that change your design, and how do you choose each Idempotency-Key? What would go wrong with a new key for every attempt — or the same key for every run**

The difference between PUT and POST changed how I handle VLAN and ACL creation in my script. PUT is used for VLANs because it can create or update a VLAN safely, even when the same request is repeated. However, POST is used for ACL entries, so I generate an Idempotency-Key using a SHA256 fingerprint of each ACL configuration together with my student ID prefix.

The same key is reused for retries of the same operation. If I generate a new key for every attempt, the API may treat each retry as a new request and create duplicates. If I reuse the same key for every different operation, the API may return an old result or reject a different request body.

### Question 4
**What happens if two people run sync.py with different intents at the same moment? What would the API need to make that safe?**

If two people run sync.py with different intent files at the same time, their changes may conflict because both scripts can read the same initial configuration and then apply different updates. For example, one script may create a VLAN while the other script deletes it.

To make this safe, the API should support locking or version checking using mechanisms such as ETags and conditional requests. It should also support transactions to prevent conflicting changes from leaving the configuration in an inconsistent state.

### Question 5
**Where are your credentials, and how did you make sure no token or password is in your repository?**

My credentials are stored in environment variables named LAB_USERNAME and LAB_PASSWORD instead of being written directly in the Python files. The scripts read these variables when they need to authenticate with the API.

The access token is kept in memory while the script is running and is not saved in the repository. I also checked the files before committing to make sure that no actual password or token was included in GitHub.


