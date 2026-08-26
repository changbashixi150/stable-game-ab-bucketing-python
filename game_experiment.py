"""Assign game backend users to a stable A/B experiment bucket."""
import hashlib
import json
import sys

from infrai import infrai


def bucket_for(user_id: str, experiment: str) -> str:
    """Hash the experiment and user together so a user stays in one bucket."""
    digest = hashlib.sha256(f"{experiment}:{user_id}".encode("utf-8")).digest()
    return "A" if int.from_bytes(digest[:8], "big") % 2 == 0 else "B"


def assign_user(user_id: str, experiment: str = "game_backend_matchmaking_v2") -> dict:
    """Return the local assignment and the remote flag value used by the service."""
    local_bucket = bucket_for(user_id, experiment)
    flag = infrai.flags.get_value(experiment, default_value="enabled")
    return {"user_id": user_id, "experiment": experiment, "bucket": local_bucket, "flag": flag}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python game_experiment.py USER_ID")
    print(json.dumps(assign_user(sys.argv[1]), indent=2, sort_keys=True))
