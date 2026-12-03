#!/usr/bin/env python3
"""Measure the FFT window-processing pipeline without changing main.cpp."""

import csv
import json
import os
from pathlib import Path
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
COMPILER = os.environ.get("CXX", "clang++")

HARNESS = r'''
#include <algorithm>
#include <chrono>
#include <random>

volatile double checksum = 0.0;

template <class F>
double measure(F run, size_t repeats) {
    run();
    // Batch short transforms so timer overhead and CPU wake-up do not dominate.
    for (;;) {
        const auto start = std::chrono::steady_clock::now();
        for (size_t repeat = 0; repeat < repeats; ++repeat) {
            run();
        }
        const auto elapsed = std::chrono::steady_clock::now() - start;
        if (std::chrono::duration<double, std::milli>(elapsed).count() >= 20.0) {
            break;
        }
        repeats *= 2;
    }
    std::vector<double> times;
    for (size_t attempt = 0; attempt < 5; ++attempt) {
        const auto start = std::chrono::steady_clock::now();
        for (size_t repeat = 0; repeat < repeats; ++repeat) {
            run();
        }
        const auto finish = std::chrono::steady_clock::now();
        times.push_back(std::chrono::duration<double, std::milli>(finish - start).count() / repeats);
    }
    std::sort(times.begin(), times.end());
    return times[times.size() / 2];
}

int main() {
    std::mt19937_64 generator(42);
    std::cout << std::setprecision(17);
    std::cout << "windows,samples,total_ms,per_window_ms\n";

    for (size_t windows : {16, 32, 64, 128, 256, 512, 1024, 2048}) {
        const size_t n = BLOCK + (windows - 1) * STEP;
        std::vector<short> signal(n);
        for (auto &sample : signal) {
            sample = static_cast<int>(generator() % 65536) - 32768;
        }
        const double total = measure([&]() {
            double sum = 0.0;
            for (size_t start = 0; start + BLOCK <= n; start += STEP) {
                std::vector<double> block(signal.begin() + start, signal.begin() + start + BLOCK);
                hw_transform(block);
                std::vector<std::complex<double>> spectrum(block.begin(), block.end());
                fft(spectrum);
                sum += get_max(spectrum);
            }
            checksum = sum;
        }, 1);
        std::cout << windows << ',' << n << ',' << total << ',' << total / windows << '\n';
    }

    // Known spectra: an impulse, a constant and a sine with a negative forward phase.
    for (size_t n : {1, 2, 8, 64, 4096}) {
        std::vector<std::complex<double>> impulse(n);
        impulse[0] = 1.0;
        fft(impulse);
        for (const auto &value : impulse) {
            if (std::abs(value - 1.0) > 1e-10) {
                throw std::runtime_error("Impulse test failed");
            }
        }
        std::vector<std::complex<double>> constant(n, 2.0);
        fft(constant);
        if (std::abs(constant[0] - double(2 * n)) > 1e-10) {
            throw std::runtime_error("Constant test failed");
        }
        for (size_t k = 1; k < n; ++k) {
            if (std::abs(constant[k]) > 1e-10) {
                throw std::runtime_error("Constant nonzero bin test failed");
            }
        }
    }
    std::vector<std::complex<double>> sine = {0.0, 1.0, 0.0, -1.0};
    fft(sine);
    if (std::abs(sine[0]) > 1e-10 || std::abs(sine[2]) > 1e-10 ||
        std::abs(sine[1] - std::complex<double>(0.0, -2.0)) > 1e-10 ||
        std::abs(sine[3] - std::complex<double>(0.0, 2.0)) > 1e-10) {
        throw std::runtime_error("Sine test failed");
    }

    std::vector<double> empty;
    hw_transform(empty);
    std::vector<double> hann(4096, 1.0);
    hw_transform(hann);
    for (size_t j = 0; j < hann.size(); ++j) {
        if (hann[j] < 0.0 || hann[j] > 1.0 ||
            std::abs(hann[j] - hann[hann.size() - 1 - j]) > 1e-12) {
            throw std::runtime_error("Hann window test failed");
        }
    }
    if (std::abs(hann.front()) > 1e-12 || std::abs(hann.back()) > 1e-12) {
        throw std::runtime_error("Hann endpoints test failed");
    }

    mp3dec_t decoder;
    mp3dec_file_info_t info{};
    if (mp3dec_load(&decoder, "input.mp3", &info, nullptr, nullptr) || info.channels != 1) {
        MINIMP3_FREE(info.buffer);
        throw std::runtime_error("Cannot load mono input.mp3");
    }
    const size_t windows = info.samples < BLOCK ? 0 : 1 + (info.samples - BLOCK) / STEP;
    double first = 0.0;
    if (windows != 0) {
        std::vector<double> block(info.buffer, info.buffer + BLOCK);
        hw_transform(block);
        std::vector<std::complex<double>> spectrum(block.begin(), block.end());
        fft(spectrum);
        first = get_max(spectrum);
    }
    std::cerr << std::setprecision(17)
              << "{\"samples\":" << info.samples << ",\"sample_rate\":" << info.hz
              << ",\"windows\":" << windows << ",\"first\":" << first
              << ",\"analytic_tests_passed\":true}\n";
    MINIMP3_FREE(info.buffer);
}
'''


def main():
    source = (PROJECT / "main.cpp").read_text()
    prefix = source[:source.index("signed main()")]
    with tempfile.TemporaryDirectory(prefix=".benchmark-", dir=HERE) as directory:
        cpp = Path(directory) / "benchmark.cpp"
        binary = Path(directory) / "benchmark"
        cpp.write_text(prefix + HARNESS)
        subprocess.run(
            [COMPILER, "-std=c++20", "-O2", "-I", str(PROJECT), str(cpp), "-o", str(binary)],
            check=True,
        )
        result = subprocess.run([str(binary)], cwd=PROJECT, text=True, capture_output=True, check=True)

    (HERE / "benchmark.csv").write_text(result.stdout)
    summary = json.loads(result.stderr)
    summary["compiler"] = subprocess.check_output([COMPILER, "--version"], text=True).splitlines()[0]
    summary["flags"] = "-std=c++20 -O2"
    rows = list(csv.DictReader(result.stdout.splitlines()))
    summary["time_growth_last_doubling"] = float(rows[-1]["total_ms"]) / float(rows[-2]["total_ms"])
    (HERE / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")

    table = []
    for row in rows:
        table.append(f'{row["windows"]} & {row["samples"]} & {float(row["total_ms"]):.3f} & {float(row["per_window_ms"]):.4f} \\\\')
    (HERE / "benchmark_rows.tex").write_text("\n".join(table) + "\n")
    metrics = {
        "TimeGrowth": f'{summary["time_growth_last_doubling"]:.2f}',
        "FirstTime": f'{float(rows[0]["total_ms"]):.3f}',
        "LastTime": f'{float(rows[-1]["total_ms"]):.3f}',
        "AudioSamples": str(summary["samples"]),
        "AudioRate": str(summary["sample_rate"]),
        "AudioWindows": str(summary["windows"]),
        "AudioFirst": f'{summary["first"]:.6f}',
    }
    (HERE / "metrics.tex").write_text("\n".join(
        f"\\newcommand{{\\{name}}}{{{value}}}" for name, value in metrics.items()
    ) + "\n")
    print(result.stdout, end="")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
