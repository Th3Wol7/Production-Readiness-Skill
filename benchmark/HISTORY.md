# Historical failure replay

The optional [observer](observe_history.py) exercises three entries from the historical library. [The runner](replay_history.py) freezes one set of expectations before evaluating either environment. It uses independent JSON artifact reads. There is no application network traffic.

| Upstream record | Earlier behavior | Later behavior |
|---|---|---|
| [pandas duplicate detection](https://github.com/pandas-dev/pandas/issues/55755) | A repeated date after a missing timestamp was reported unique after a monotonicity check | The index was nonunique in both read orders |
| [pandas chunk sizing](https://github.com/pandas-dev/pandas/issues/56323) | A skipped row at position six allowed a three-row batch under a two-row limit | Every batch respected the bound and the remaining records matched |
| [HTTPX repeated headers](https://github.com/encode/httpx/pull/2038) | Updating from two same-name entries retained only the second | Both values survived in order |

The first skip pattern exercised a working path on both versions. It remains a fourth check. A separate HTTPX 0.21.3 run still lost a repeated header. Version 0.22.0 contains the relevant change.

## Reproduce

Use two prebuilt, isolated Python 3.12 environments with NumPy 1.26.4. The earlier versions are pandas 2.1.4 and HTTPX 0.21.2. The comparison uses pandas 2.2.0 and HTTPX 0.22.0. These historic environments include packages with known advisories. Keep them offline during testing, use only synthetic fixtures and never use them as application dependencies. Neither environment is installed with the skill. This optional replay is separate from normal CI.

```sh
python -B benchmark/replay_history.py /path/to/earlier/python /path/to/later/python
```

The observed earlier run failed three named obligations. The later run verified four of four with no exclusions. This is evidence about those three cases and one control. It does not validate the other indexed release entries or establish a general advantage over standing instructions.
