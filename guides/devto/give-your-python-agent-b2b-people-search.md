# How to give a Python agent a people search tool with a hard spending limit

A user asks, “How many heads of growth work at fintech companies in New York?” The agent needs a count. Fetching five full profiles and their email addresses would answer a different question and could spend ten credits.

We maintain the PeopleSearch.im Python SDK. Here is how to give an agent access to the count while keeping the paid call under the application's control. The example runs without a model, a key or a purchase. It makes one public search. The paid path uses a test double.

## Give the model one tool

Install the [Python package](https://pypi.org/project/peoplesearch/) with `python -m pip install peoplesearch`. Run the following snippets in the same interpreter.

```python
from peoplesearch import (
    PeopleSearchClient,
    PeopleSearchError,
    openai_tool_schemas,
    run_tool_dict,
)

query = "Heads of growth at fintech companies in New York"
schemas = openai_tool_schemas(["search_people"])
assert [s["function"]["name"] for s in schemas] == ["search_people"]

def preview(text):
    return run_tool_dict(
        "search_people", {"query": text, "limit": 3},
        client=PeopleSearchClient(api_key=""),
    )

result = preview(query)
if result.get("ok"):
    print(result["summary"])
    print(result["total"], "matches")
    print(len(result.get("results", [])), "previews")
else:
    print("Search unavailable", result.get("status"), result.get("error"))
```

The two counts measure different things. The first is the size of the matching population. The second is the size of the page you received. If a shared notebook hits a rate limit, the result can have `ok=False`. Reporting zero matches in that case would turn a failed request into an answer.

The schema describes what the model can request. The application still has to enforce it. When dispatching a tool call, bind the handler to `preview`. Never forward an arbitrary model-supplied tool name to a client with billing access.

## Put a price on a single approval

Suppose a user later requests five full profiles with work emails. At the [published base rate of $5 per 100 credits](https://peoplesearch.im/pricing?pack=starter), each credit works out to five cents. Each new profile costs one credit, with one more for an email. The email credit is refunded on a miss. Budget for the maximum in advance.

```python
def ceiling(count):
    if type(count) is not int or not 1 <= count <= 100:
        raise ValueError("Choose between 1 and 100 profiles")
    return 2 * count

assert ceiling(5) == 10
print(ceiling(5) * 5, "cents at the base rate")
```

A subtle bug appears at the boundary. In version 0.4.1, the SDK tool uses `int(a.get("count") or 5)`. A zero can become the default batch of five. Reject zero before it reaches that tool. Reject booleans too, because Python treats `True` as an integer in many contexts.

## Exercise the failure path without making a purchase

A real deployment would read a key from a secret store on the server, as described in the [API key documentation](https://peoplesearch.im/developers). For this test, inject a client that always returns a payment error. Use a single approval for a fixed query and count. The model never gets to supply the approval.

```python
class EmptyAccount:
    calls = 0

    def deliver_people(self, query, *, count, with_email):
        self.calls += 1
        raise PeopleSearchError("No credits left", status_code=402)

def run_once(client, approvals, approval_id, budget):
    if approval_id not in approvals:
        return "missing or already used approval"
    text, count = approvals[approval_id]
    if ceiling(count) > budget:
        return "over budget"
    del approvals[approval_id]
    reply = run_tool_dict(
        "find_people_with_emails",
        {"query": text, "count": count, "with_email": True},
        client=client,
    )
    if reply.get("status") == 402:
        return "pause for the account owner"
    if not reply.get("ok"):
        return "check the request before retrying"
    return "completed"

client = EmptyAccount()
approvals = {"example": (query, 5)}
assert run_once(client, approvals, "example", 9) == "over budget"
assert client.calls == 0
assert run_once(client, approvals, "example", 10) == "pause for the account owner"
assert run_once(client, approvals, "example", 10) == "missing or already used approval"
assert client.calls == 1
assert "example" not in approvals
```

The SDK turns the HTTP error into a dictionary. An exception handler around the tool alone would miss the 402. A real response can include an account-specific `top_up_url`. Keep that URL in the account owner's private interface, outside the agent transcript and shared notebook output.

## What changes with two workers?

The dictionary above works for a single sequential test. Two workers need a shared transaction that claims the approval and reserves the maximum cost together. Only the worker that claims the approval gets to make the call. If the connection drops after the server processes it, keep that approval pending until you can reconcile the outcome. A retry with a fresh approval could pay twice.

Simulate a timeout after the server receives the request. The only thing the caller knows for sure is that it sent a request. The second attempt must stop before it touches the network.

```python
class LostResponse:
    calls = 0

    def deliver_people(self, query, *, count, with_email):
        self.calls += 1
        raise TimeoutError("Response lost")

uncertain = LostResponse()
approvals["next"] = (query, 5)
try:
    run_once(uncertain, approvals, "next", 10)
except TimeoutError:
    print("Check the original request before authorizing another.")

assert run_once(uncertain, approvals, "next", 10) == "missing or already used approval"
assert uncertain.calls == 1
```

This protects one approval, even when the response disappears. It cannot tell you whether the server charged the account. That is why a production system needs a record of the pending request that survives a restart.

*The PeopleSearch.im team used AI to prepare this walkthrough and tested the examples against the Python SDK.*
