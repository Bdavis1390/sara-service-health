# Sara Service Health

[Try the beta examples and share feedback](BETA.md)

A small, dependency-free Python utility for distinguishing a running process
from a service ready to do useful work. It classifies observations supplied by
the caller; it does not contact endpoints, inspect hosts, or collect telemetry.

Run the tests with Python 3.8 or newer:

    python3 -m unittest discover -v

The two Python files were extracted from `tools/oss_health/` at Sara_pro
commit `234ef0c7fb4b11ffe3c79095d888afada61118c8`.
The original extraction added only license and copyright headers. The
standalone project has since added count validation and the optional policy below.

The MIT license applies to this standalone distribution. It does not license
the rest of Sara_pro or any other WorldShepherd software.

## Optional strict capacity observation

```python
from semantic_health import HealthSample, assess

sample = HealthSample(True, True, 5.0, 5.0,
                      operational_entities=None, expected_min_entities=1)
assert assess(sample).service_ready  # existing compatibility policy
strict = assess(sample, require_capacity_observation=True)
assert not strict.service_ready
assert "operational_entity_count_missing" in strict.reasons
```

When this policy is enabled, a configured minimum (including zero) requires
an observed count. A known zero remains a valid observation. Without a
configured minimum the policy does not add a new requirement. Existing
unavailable/stale/degraded precedence is unchanged; missing capacity by
itself is degraded/not ready, not a proven observed capacity deficit.
