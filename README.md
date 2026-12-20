# Sara Service Health

[Try the beta examples and share feedback](BETA.md)

A small, dependency-free Python utility for distinguishing a running process
from a service ready to do useful work. It classifies observations supplied by
the caller; it does not contact endpoints, inspect hosts, or collect telemetry.

Run the tests with Python 3.8 or newer:

    python3 -m unittest discover -v

The two Python files were extracted from `tools/oss_health/` at Sara_pro
commit `234ef0c7fb4b11ffe3c79095d888afada61118c8`.
Only the license and copyright headers were added to their source.

The MIT license applies to this standalone distribution. It does not license
the rest of Sara_pro or any other WorldShepherd software.
