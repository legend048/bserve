# Benchmark Results

Measured with `python3 benchmarks/bench.py ./target/bserve` on native Linux `ext4` (zero WSL2 9P overhead).

## Environment

- **CPU:** AMD Ryzen AI 9 HX 370 w/ Radeon 890M (24 logical CPUs)
- **Memory:** 15 GiB RAM
- **OS:** Ubuntu 24.04 on WSL2 (`Linux 6.18.58.1-microsoft-standard-WSL2 x86_64`, `glibc 2.43`)
- **Filesystem:** `ext4` (`/home/prakhar/projects/bserve`)
- **Blood compiler:** `blood 0.0.27` (`#b574eb11`, release build)
- **C compiler / linker:** Ubuntu `clang 18.1.8` / `LLD 18.1.8`
- **Python:** `3.14.4` (`python3 -m http.server`)
- **Node.js:** `v24.22.1` (minimal `http.createServer` static handler)
- **BusyBox `httpd`:** Not installed on this host

## Methodology

- Each server binds to `127.0.0.1` on an ephemeral port with request logging disabled where supported (`--quiet --no-color` for `bserve`).
- Cold startup time is measured from process spawn until the first `GET /index.html` returns `200 OK`.
- After a 100-request warm-up (`c=4`), `benchmarks/bench.py` issues persistent HTTP/1.1 keep-alive `GET /index.html` requests across worker threads (`c=1` for 500 requests, `c=16` for 2,000 requests, `c=64` for 4,000 requests).
- Peak RSS (`VmRSS`) is sampled from `/proc/<pid>/status` right after the load finishes.
- Binary size is measured on the stripped `target/bserve` executable (`1,681,496` bytes).
- Note: throughput numbers reflect the Python `ThreadPoolExecutor` + `http.client` client driver as well as the servers; they are reproducible relative comparisons on this machine rather than peak server ceilings.

## Summary

| Server | Startup | RSS | Binary | `c=1` RPS | `c=16` RPS | `c=64` RPS | Errors |
|---|---:|---:|---:|---:|---:|---:|---:|
| `bserve` (release) | **18.41 ms** | **3.50 MiB** | **1.60 MiB** | **755.1** | 1,458.7 | **1,504.7** | 0 |
| `python3 -m http.server` | 135.42 ms | 23.15 MiB | n/a | 302.6 | 370.1 | 366.7 | 0 |
| `node http.createServer` | 246.62 ms | 68.45 MiB | n/a | 337.1 | **1,461.3** | 1,424.1 | 0 |

## Latency Breakdown

### `c=1` (500 requests)

| Server | Avg | P50 | P95 | P99 |
|---|---:|---:|---:|---:|
| `bserve` (release) | 1.318 ms | 1.141 ms | 2.137 ms | 3.229 ms |
| `python3 -m http.server` | 3.297 ms | 3.121 ms | 4.649 ms | 5.224 ms |
| `node http.createServer` | 2.957 ms | 2.844 ms | 4.122 ms | 5.919 ms |

### `c=16` (2,000 requests)

| Server | Avg | P50 | P95 | P99 |
|---|---:|---:|---:|---:|
| `bserve` (release) | 10.608 ms | 9.136 ms | 23.362 ms | 33.976 ms |
| `python3 -m http.server` | 39.478 ms | 13.966 ms | 209.667 ms | 1,029.576 ms |
| `node http.createServer` | 10.769 ms | 10.102 ms | 17.769 ms | 24.237 ms |

### `c=64` (4,000 requests)

| Server | Avg | P50 | P95 | P99 |
|---|---:|---:|---:|---:|
| `bserve` (release) | 35.287 ms | 26.577 ms | 92.094 ms | 134.489 ms |
| `python3 -m http.server` | 161.103 ms | 17.833 ms | 1,040.066 ms | 2,056.076 ms |
| `node http.createServer` | 39.564 ms | 31.558 ms | 99.520 ms | 144.217 ms |

## Reproducing

```sh
blood build bserve.main --release -o target/bserve
python3 benchmarks/bench.py ./target/bserve
```
