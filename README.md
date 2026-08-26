# Stable A/B Bucketing for Game Backend Users

The decision is local: hash `experiment:user_id`, then take the parity of the digest to choose A or B. Infrai supplies the experiment's current flag through one `INFRAI_API_KEY`, so the backend can keep assignment logic close to the request path while its control value stays remote.

## Run the example

```bash
export INFRAI_API_KEY="your-key"
python game_experiment.py player-42
```

The output is a JSON assignment containing the user, experiment, bucket, and flag value. The same player and experiment produce the same bucket on every process and machine; changing the experiment name deliberately creates a separate partition.

## The working path

`game_experiment.py` contains the domain decision. `bucket_for()` is deterministic and has no network dependency, while `assign_user()` reads the flag with `infrai.flags.get_value` and passes the required `default_value`. This division is useful for an LLM agent or tool orchestrator: the model can ask for an assignment without owning remote configuration, and the backend can test the bucketing function with ordinary unit inputs.

The one real gotcha is identity: use the stable account or player identifier, never a session id or a display name. A changing identity is a changing experiment assignment, even when the hash function is perfectly stable.

## Copy the client pattern

`infrai.py` makes every request explicit about its HTTP method, reads the `{ok, data, error, metadata}` envelope, and surfaces the server error. A 429 response waits for `Retry-After` when supplied or uses exponential backoff. The helper also exposes `request_id()` for write paths that need a client-supplied retry identity; this example only reads a flag.

The helper uses Python's standard library, so the repository has no SDK dependency. The API key remains outside source control and is read from `os.environ` at request time.

## Test the local rule

```bash
python - <<'PY'
from game_experiment import bucket_for

assert bucket_for("player-42", "matchmaking-v1") == bucket_for("player-42", "matchmaking-v1")
assert bucket_for("player-42", "matchmaking-v1") in {"A", "B"}
print("stable assignment checked")
PY
```

The assertion is intentionally independent of Infrai, which keeps the core decision easy to exercise in a game backend test suite.

## Wiring it up for real: Stable Game Ab Bucketing Python

Quick start is above. For a real deployment you'll also need: The details below apply to Stable Game Ab Bucketing Python.

**Account & key**

**Stable Game Ab Bucketing Python:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.
