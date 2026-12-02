#!/usr/bin/env python3
"""Check both Dijkstra implementations against Floyd and compare their timings."""

import json
import platform
import random
import statistics
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path


DIRECTORY = Path(__file__).resolve().parent
SOURCE = DIRECTORY.parent / "main.cpp"
FLAGS = ["-std=c++17", "-O2", "-Wall", "-Wextra", "-Wpedantic"]
SIZES = [2000, 4000, 8000, 16000, 32000]
REPEATS = 5
SEED = 20261202
TEMP_ROOT = Path("/private/var/folders/xy/dmt82q5n2kg5hs2yhjrnzgj80000gn/T/opencode")

REFERENCE = r"""
#include <cstdint>
#include <iostream>
#include <utility>
#include <vector>

const std::int64_t INF_DISTANCE = 1'000'000'000'000'000'000;

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int n;
    int m;
    int s;
    int f;
    std::cin >> n >> m >> s >> f;
    --s;
    --f;
    std::vector<std::vector<std::pair<int, std::int64_t>>> g(n);
    for (int i = 0; i < m; ++i) {
        int v;
        int u;
        int w;
        std::cin >> v >> u >> w;
        --v;
        --u;
        g[v].push_back({u, w});
        g[u].push_back({v, w});
    }

    std::vector<std::int64_t> d(n, INF_DISTANCE);
    std::vector<bool> used(n, false);
    d[s] = 0;
    for (int i = 0; i < n; ++i) {
        int v = -1;
        for (int u = 0; u < n; ++u) {
            if (!used[u] && (v == -1 || d[u] < d[v])) {
                v = u;
            }
        }
        if (v == -1 || d[v] == INF_DISTANCE) {
            break;
        }
        used[v] = true;
        for (const auto& [u, w] : g[v]) {
            if (d[u] > d[v] + w) {
                d[u] = d[v] + w;
            }
        }
    }

    if (d[f] == INF_DISTANCE) {
        std::cout << "No solution\n";
    } else {
        std::cout << d[f] << '\n';
    }
}
"""


def encode(n, edges, s, f):
    return (f"{n} {len(edges)}\n{s + 1} {f + 1}\n" + "".join(
        f"{v + 1} {u + 1} {w}\n" for v, u, w in edges
    )).encode()


def optimum(n, edges, s, f):
    d = [[float("inf")] * n for _ in range(n)]
    for v in range(n):
        d[v][v] = 0
    for v, u, w in edges:
        d[v][u] = min(d[v][u], w)
        d[u][v] = min(d[u][v], w)
    for k in range(n):
        for v in range(n):
            for u in range(n):
                d[v][u] = min(d[v][u], d[v][k] + d[k][u])
    return "No solution" if d[s][f] == float("inf") else str(d[s][f])


def run(binary, data):
    return subprocess.run(
        [str(binary)], input=data, capture_output=True, check=True, timeout=30,
    ).stdout.decode().strip()


def check(binaries, cases):
    for n, edges, s, f in cases:
        data = encode(n, edges, s, f)
        expected = optimum(n, edges, s, f)
        for binary in binaries:
            actual = run(binary, data)
            assert actual == expected, (binary.name, n, edges, s, f, expected, actual)


def measure(binary, input_file):
    input_file.seek(0)
    subprocess.run([str(binary)], stdin=input_file,
                   stdout=subprocess.DEVNULL, check=True)
    timings = []
    for _ in range(REPEATS):
        input_file.seek(0)
        start = time.perf_counter()
        subprocess.run([str(binary)], stdin=input_file,
                       stdout=subprocess.DEVNULL, check=True)
        timings.append((time.perf_counter() - start) * 1000)
    return {"median_ms": statistics.median(timings), "runs_ms": timings}


def main():
    rng = random.Random(SEED)
    cases = [
        (1, [], 0, 0),
        (2, [], 0, 1),
        (2, [(0, 1, 7)], 1, 0),
        (3, [(0, 2, 10), (0, 1, 2), (1, 2, 3)], 0, 2),
        (4, [(0, 1, 2), (2, 3, 1)], 0, 3),
        (3, [(0, 1, 0), (1, 2, 0), (0, 2, 5)], 0, 2),
        (3, [(0, 0, 0), (0, 1, 8), (0, 1, 2), (1, 2, 3)], 0, 2),
        (3, [(0, 1, 2_000_000_000), (1, 2, 2_000_000_000)], 0, 2),
    ]
    fixed_count = len(cases)
    for _ in range(250):
        n = rng.randint(1, 10)
        edges = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 100))
                 for _ in range(rng.randint(0, n * n))]
        cases.append((n, edges, rng.randrange(n), rng.randrange(n)))

    temp_dir = str(TEMP_ROOT) if TEMP_ROOT.is_dir() else None
    with tempfile.TemporaryDirectory(prefix="lab03-report-", dir=temp_dir) as work:
        work = Path(work)
        binary = work / "lab03"
        reference_source = work / "reference.cpp"
        reference_source.write_text(REFERENCE)
        reference_binary = work / "reference"
        subprocess.run(["c++", *FLAGS, str(SOURCE), "-o", str(binary)], check=True)
        subprocess.run(["c++", *FLAGS, str(reference_source), "-o",
                        str(reference_binary)], check=True)
        check([binary, reference_binary], cases)
        print(f"Correctness: {fixed_count} fixed + 250 random cases passed for both programs.",
              flush=True)
        rows = []
        for n in SIZES:
            dataset_rng = random.Random(SEED + n)
            edges = [(v, v + 1, dataset_rng.randint(1, 1000)) for v in range(n - 1)]
            for _ in range(3 * n):
                v = dataset_rng.randrange(n)
                u = dataset_rng.randrange(n - 1)
                if u >= v:
                    u += 1
                edges.append((v, u, dataset_rng.randint(1, 1000)))
            data = encode(n, edges, 0, n - 1)
            expected = run(reference_binary, data)
            assert run(binary, data) == expected, (n, "benchmark answer mismatch")
            with tempfile.TemporaryFile(dir=work) as input_file:
                input_file.write(data)
                input_file.flush()
                row = {"n": n, "m": len(edges), "answer": expected,
                       "lab": measure(binary, input_file),
                       "linear_scan": measure(reference_binary, input_file)}
            rows.append(row)
            print(f"N={n}, M={len(edges)}: lab={row['lab']['median_ms']:.3f} ms; "
                  f"linear scan={row['linear_scan']['median_ms']:.3f} ms", flush=True)

    results = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "compiler": subprocess.check_output(["c++", "--version"], text=True).splitlines()[0],
        "flags": FLAGS, "seed": SEED, "repeats": REPEATS,
        "fixed_cases": fixed_count, "random_cases": 250,
        "correctness_reference": "Floyd-Warshall; both binaries checked on all small cases",
        "method": "wall clock including process startup, input and output to /dev/null; one warmup per binary and size",
        "dataset": "connected undirected graph: chain plus 3N random edges; M=4N-1; weights 1..1000; s=1, f=N; parallel edges allowed",
        "measurements": rows,
    }
    (DIRECTORY / "results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
