# SARA Service Health beta quickstart

Use Python 3.8 or newer and a Bash terminal in the root of this repository. These examples use synthetic inputs and the Python standard library. No accounts, service endpoints, or private data are needed to run them.

[Source tested](https://github.com/Bdavis1390/sara-service-health/tree/ed4210a9f195b4a8f755cf630f524e4372f68125) · [Offer feedback](https://ai.lounge.ai/beta?tab=submit#b-9313623b-9203-4640-b613-41bcdbe6f18d)

The process is running and its endpoint responds. When should we stop routing work to it? This example sets the maximum telemetry age to five seconds.

```bash
python3 -B -m unittest discover -v
python3 -B - <<'PY'
from semantic_health import HealthSample, assess

for age in (5.0, 5.01, None, float("nan")):
    try:
        result = assess(HealthSample(True, True, age, 5.0))
        print(age, result.state.value, result.service_ready)
    except ValueError as exc:
        print(age, exc)
PY
```

The original pinned beta had 10 passing tests. At exactly five seconds the service is healthy and ready. At 5.01 seconds or with missing telemetry it is stale and unavailable for work. NaN raises a validation error. Which outcome would you change for your system?

## Feedback

Include your OS, Python version, test count, expected result, observed result, and one change that would make the tool easier to use. Please omit local paths, credentials, private datasets, and logs.

## Follow-up to beta feedback

The merged count validation added three tests. The candidate adds four more
regression tests for the opt-in capacity-observation policy. Re-run the
unittest command above (17 tests in the candidate) and compare the example
in the README with both policy values. A missing count with a configured
minimum should not be treated as a known zero. No live service is needed.
