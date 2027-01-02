# Revoked grant replay on Agent Memory Guard 0.4.0

On 2 January 2027, we repeated [vgudur-dev’s replay in Liquid Memory #12](https://github.com/SAWM-io/liquid-memory/blob/69d2f0acad46284a6f26e9f38b83fdb99f47bd46/community/reports/2027-01-02-amg-revoked-permission.md) and ran [ulookme’s test file from OWASP #248](https://github.com/OWASP/www-project-agent-memory-guard/blob/f10c7d292c06d736aa177ffa56cdbb3135028916/tests/test_expired_permission_recall.py) against the [PyPI release](https://pypi.org/project/agent-memory-guard/0.4.0/). The [five output lines](replay.txt) matched the published example byte for byte. [All 13 tests passed](pytest.txt).

| Current grant | Earlier success | Earlier denial |
| --- | --- | --- |
| Revoked | 0 calls | 0 calls |
| Active | 1 call | 1 call |

The counts refer to simulated repeat reads. In every case the earlier outcome remained readable. Agent Memory Guard kept the record classified as `tool_observation` and refused promotion to `policy` or `verified_preference`, even with `verified=True`. The test stores the revocation as a separate entry.

**Scope.** The local grant check decides whether to call the read stub. The caller also chooses which entries count as instructions. We ran only the example and the single test file, with fictional data, no credentials and network access disabled during execution. No hosted service, Basira or Liquid Memory code ran.

## Reproduce

We used CPython 3.13.7 on macOS arm64, pip 25.2 and seven PyPI wheels. The [input checksums](inputs.sha256) include the platform-specific PyYAML wheel. On a matching platform, use an empty directory containing a copy of `inputs.sha256`. Fetch and inspect the inputs before running the offline step.

```sh
set -eu
curl -fsSL https://raw.githubusercontent.com/SAWM-io/liquid-memory/69d2f0acad46284a6f26e9f38b83fdb99f47bd46/community/reports/2027-01-02-amg-revoked-permission.md -o report.md
curl -fsSL https://raw.githubusercontent.com/OWASP/www-project-agent-memory-guard/f10c7d292c06d736aa177ffa56cdbb3135028916/tests/test_expired_permission_recall.py -o test_expired_permission_recall.py
sed -n '/^```python$/,/^```$/p' report.md | sed '1d;$d' > replay.py
sed -n '/^```text$/,/^```$/p' report.md | sed '1d;$d' > expected.txt
python3.13 -I -m venv venv
venv/bin/python -I -m pip download --only-binary=:all: --dest wheels \
  --index-url https://pypi.org/simple agent-memory-guard==0.4.0 pytest==8.4.2 \
  PyYAML==6.0.3 pluggy==1.6.0 iniconfig==2.3.0 packaging==25.0 Pygments==2.19.2
shasum -a 256 -c inputs.sha256
```

With networking disabled, run the following in the same directory. The test names and pass count should match. Elapsed time can vary.

```sh
set -eu
venv/bin/python -I -m pip install --no-index --no-deps wheels/*.whl
printf '[pytest]\n' > pytest.ini
env -i PATH=/usr/bin:/bin venv/bin/python -I -B replay.py > replay.txt
cmp expected.txt replay.txt
env -i PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
  venv/bin/python -I -B -m pytest -c pytest.ini --noconftest \
  -p no:cacheprovider --color=no -q -rA test_expired_permission_recall.py
```
