#!/usr/bin/env python3
"""Measure main.cpp against a histogram solution with linear boundary searches."""

import json
import platform
import statistics
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path


DIRECTORY = Path(__file__).resolve().parent
FLAGS = ["-std=c++17", "-O2", "-Wall", "-Wextra", "-Wpedantic"]
SIZES = [100, 200, 400, 800, 1600]
REPEATS = 5

REFERENCE = r"""
#include <algorithm>
#include <iostream>
#include <vector>

int main() {
    int n;
    int m;
    std::cin >> n >> m;
    std::vector<std::vector<int>> matrix(n, std::vector<int>(m));
    std::vector<std::vector<int>> dp(n, std::vector<int>(m));
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < m; ++j) {
            char digit;
            std::cin >> digit;
            matrix[i][j] = digit - '0';
        }
    }
    for (int j = 0; j < m; ++j) {
        dp[0][j] = (matrix[0][j] == 0);
    }
    for (int i = 1; i < n; ++i) {
        for (int j = 0; j < m; ++j) {
            dp[i][j] = matrix[i][j] == 0 ? dp[i - 1][j] + 1 : 0;
        }
    }
    int maxArea = 0;
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < m; ++j) {
            int left = j - 1;
            int right = j + 1;
            while (left >= 0 && dp[i][left] >= dp[i][j]) {
                --left;
            }
            while (right < m && dp[i][right] >= dp[i][j]) {
                ++right;
            }
            maxArea = std::max(maxArea, dp[i][j] * (right - left - 1));
        }
    }
    std::cout << maxArea << std::endl;
}
"""


def measure(binary, data, expected):
    with tempfile.TemporaryFile() as input_file:
        input_file.write(data)
        input_file.seek(0)
        warmup = subprocess.run(
            [str(binary)], stdin=input_file, stdout=subprocess.PIPE, check=True,
        )
        assert warmup.stdout.strip() == str(expected).encode(), warmup.stdout
        timings = []
        for _ in range(REPEATS):
            input_file.seek(0)
            start = time.perf_counter()
            subprocess.run([str(binary)], stdin=input_file,
                           stdout=subprocess.DEVNULL, check=True)
            timings.append((time.perf_counter() - start) * 1000)
    return {"median_ms": statistics.median(timings), "runs_ms": timings}


def main():
    rows = []
    with tempfile.TemporaryDirectory(prefix="lab01-report-") as work:
        work = Path(work)
        binary = work / "lab01"
        reference_source = work / "reference.cpp"
        reference_binary = work / "reference"
        reference_source.write_text(REFERENCE)
        subprocess.run(["c++", *FLAGS, str(DIRECTORY.parent / "main.cpp"),
                        "-o", str(binary)], check=True)
        subprocess.run(["c++", *FLAGS, str(reference_source),
                        "-o", str(reference_binary)], check=True)
        for size in SIZES:
            data = (f"{size} {size}\n" + ("0" * size + "\n") * size).encode()
            row = {"n": size, "m": size,
                   "lab": measure(binary, data, size * size),
                   "linear_search": measure(reference_binary, data, size * size)}
            rows.append(row)
            print(f"{size}x{size}: lab={row['lab']['median_ms']:.3f} ms; "
                  f"linear search={row['linear_search']['median_ms']:.3f} ms",
                  flush=True)
    results = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "platform": platform.platform(), "machine": platform.machine(),
        "compiler": subprocess.check_output(["c++", "--version"], text=True).splitlines()[0],
        "flags": FLAGS, "repeats": REPEATS,
        "method": "wall clock including process startup, input and output to /dev/null",
        "dataset": "square all-zero matrices, expected maximum area N*M",
        "measurements": rows,
    }
    (DIRECTORY / "results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
