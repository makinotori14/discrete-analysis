#!/usr/bin/env python3
"""Check main.cpp against exhaustive search and measure it against a full scan.

Run from any directory: python3 check_and_benchmark.py
Only temporary executables are created; results.json is saved beside this file.
"""

import itertools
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
SEED = 20261101

REFERENCE = r"""
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <vector>

struct TSegment {
    std::int64_t Left;
    std::int64_t Right;
    int Id;
};

int main() {
    int n;
    std::cin >> n;
    std::vector<TSegment> segments(n);
    for (int i = 0; i < n; ++i) {
        std::cin >> segments[i].Left >> segments[i].Right;
        segments[i].Id = i;
    }
    std::int64_t m;
    std::cin >> m;
    std::int64_t boundary = 0;
    std::vector<TSegment> answer;
    while (boundary < m) {
        std::int64_t farthest = boundary;
        int chosen = -1;
        for (int i = 0; i < n; ++i) {
            if (segments[i].Left <= boundary && segments[i].Right > farthest) {
                farthest = segments[i].Right;
                chosen = i;
            }
        }
        if (chosen == -1) {
            std::cout << 0 << std::endl;
            return 0;
        }
        answer.push_back(segments[chosen]);
        boundary = farthest;
    }
    std::sort(answer.begin(), answer.end(), [](const TSegment& a, const TSegment& b) {
        return a.Id < b.Id;
    });
    std::cout << answer.size() << std::endl;
    for (const auto& segment : answer) {
        std::cout << segment.Left << ' ' << segment.Right << std::endl;
    }
}
"""


def encode(segments, target):
    return (str(len(segments)) + "\n" + "".join(
        f"{left} {right}\n" for left, right in segments
    ) + f"{target}\n").encode()


def covers(segments, target):
    boundary = 0
    for left, right in sorted(segments):
        if left > boundary:
            break
        boundary = max(boundary, right)
        if boundary >= target:
            return True
    return False


def optimum(segments, target):
    for count in range(1, len(segments) + 1):
        for subset in itertools.combinations(segments, count):
            if covers(subset, target):
                return count
    return 0


def check(binary, cases):
    for segments, target in cases:
        output = subprocess.run(
            [str(binary)], input=encode(segments, target),
            capture_output=True, check=True, timeout=10,
        ).stdout.split()
        assert output, (segments, target, "empty output")
        values = list(map(int, output))
        count = values[0]
        assert len(values) == 1 + 2 * count, (segments, target, values)
        selected = list(zip(values[1::2], values[2::2]))
        assert count == optimum(segments, target), (segments, target, values)
        remaining = iter(segments)
        for segment in selected:
            assert any(original == segment for original in remaining), (
                segments, target, "output is not an input subsequence", values,
            )
        assert count == 0 or covers(selected, target), (segments, target, values)


def measure(binary, data):
    with tempfile.TemporaryFile() as input_file:
        input_file.write(data)
        input_file.seek(0)
        # Warm up executable and input pages before recording timings.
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
        ([], 5),
        ([(1, 5)], 5),
        ([(-2, 3)], 5),
        ([(-2, 8)], 5),
        ([(0, 2), (2, 5)], 5),
        ([(0, 2), (3, 5)], 5),
        ([(3, 7), (-1, 3), (0, 2), (2, 4)], 7),
        ([(0, 2), (0, 4), (4, 8), (2, 7)], 8),
        ([(0, 2), (0, 2), (2, 5)], 5),
        ([(-5, -1), (0, 0), (0, 3), (3, 3), (3, 5)], 5),
        ([(-4_000_000_000_000_000_000, 2_000_000_000_000_000_000),
          (2_000_000_000_000_000_000, 4_000_000_000_000_000_000)],
         4_000_000_000_000_000_000),
    ]
    fixed_count = len(cases)
    for _ in range(250):
        segments = [tuple(sorted((rng.randint(-5, 15), rng.randint(-5, 15))))
                    for _ in range(rng.randint(0, 9))]
        cases.append((segments, rng.randint(1, 12)))

    with tempfile.TemporaryDirectory(prefix="lab02-report-") as work:
        work = Path(work)
        binary = work / "lab02"
        reference_source = work / "reference.cpp"
        reference_source.write_text(REFERENCE)
        reference_binary = work / "reference"
        subprocess.run(["c++", *FLAGS, str(SOURCE), "-o", str(binary)], check=True)
        subprocess.run(["c++", *FLAGS, str(reference_source), "-o",
                        str(reference_binary)], check=True)
        check(binary, cases)
        check(reference_binary, cases)
        print(f"Correctness: {fixed_count} fixed + 250 random cases passed.", flush=True)
        rows = []
        for n in SIZES:
            segments = [(i, i + 1) for i in range(n)]
            rng.shuffle(segments)
            data = encode(segments, n)
            row = {"n": n, "lab": measure(binary, data),
                   "full_scan": measure(reference_binary, data)}
            rows.append(row)
            print(f"N={n}: lab={row['lab']['median_ms']:.3f} ms; "
                  f"full scan={row['full_scan']['median_ms']:.3f} ms", flush=True)

    results = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "compiler": subprocess.check_output(["c++", "--version"], text=True).splitlines()[0],
        "flags": FLAGS, "seed": SEED, "repeats": REPEATS,
        "fixed_cases": fixed_count, "random_cases": 250,
        "method": "wall clock including process startup, input and output to /dev/null",
        "dataset": "shuffled unit segments [i, i+1], target M=N, answer K=N",
        "measurements": rows,
    }
    (DIRECTORY / "results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
