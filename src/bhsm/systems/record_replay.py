"""Compare an independently repeated numerical replay with a pinned JSON record."""
from hashlib import sha256
import json
from math import isfinite


def assert_replay(path, digest, replay, repeated, allowance):
    """Only designated float paths may differ, within their absolute error budgets."""
    frozen = path.read_bytes().replace(b"\r\n", b"\n")
    assert sha256(frozen).hexdigest() == digest, f"changed artifact: {path}"
    assert replay == repeated, f"nondeterministic replay: {path}"
    actual = json.loads(replay)
    canonical = (json.dumps(actual, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()
    assert canonical == replay, f"changed serialization: {path}"

    def check(expected, got, keys):
        assert type(got) is type(expected), (keys, type(expected), type(got))
        if isinstance(expected, dict):
            assert expected.keys() == got.keys(), (keys, expected.keys() ^ got.keys())
            for key, value in expected.items():
                check(value, got[key], keys+(key,))
        elif isinstance(expected, list):
            assert len(expected) == len(got), (keys, len(expected), len(got))
            for index, value in enumerate(expected):
                check(value, got[index], keys+(index,))
        elif isinstance(expected, float):
            assert isfinite(expected) and isfinite(got), (keys, expected, got)
            if expected.hex() != got.hex():
                limit = allowance(keys, expected)
                assert limit is not None and abs(expected-got) <= limit, (keys, expected, got, limit)
        else:
            assert expected == got, (keys, expected, got)

    check(json.loads(frozen), actual, ())
