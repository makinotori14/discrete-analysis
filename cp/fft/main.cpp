#include <vector>
#include <iostream>
#include <stdexcept>
#include <complex>
#include <cmath>
#include <numbers>
#include <iomanip>

#define MINIMP3_IMPLEMENTATION

#include "minimp3.h"
#include "minimp3_ex.h"

const size_t BLOCK = 4096;
const size_t STEP = 1024;

std::vector<short> decoder() {
    mp3dec_t mp3d;
    mp3dec_file_info_t info;
    if (mp3dec_load(&mp3d, "input.mp3", &info, NULL, NULL)) {
        throw std::runtime_error("Decode error");
    }
    std::vector<short> res(info.buffer, info.buffer + info.samples);
    if (info.channels == 2) {
        throw std::runtime_error("Only mono support =(");
    }
    free(info.buffer);
    return res;
}

std::vector<std::complex<double>> dft(std::vector<double> &v) {
    const size_t n = v.size();
    std::vector<std::complex<double>> result(n);

    for (size_t k = 0; k < n; ++k) {
        for (size_t j = 0; j < n; ++j) {
            const double angle = -2.0 * std::numbers::pi * k * j / n;
            result[k] += v[j] * std::complex<double>(std::cos(angle), std::sin(angle));
        }
    }

    return result;
}

void fft(std::vector<std::complex<double>> &v) {
    const size_t n = v.size();
    if (n <= 1) {
        return;
    }

    for (size_t i = 1, j = 0; i < n; ++i) {
        size_t bit = n / 2;
        while (j & bit) {
            j ^= bit;
            bit /= 2;
        }
        j ^= bit;

        if (i < j) {
            std::swap(v[i], v[j]);
        }
    }

    for (size_t len = 2; len <= n; len *= 2) {
        const double angle = -2.0 * std::numbers::pi / len;
        const std::complex<double> root(std::cos(angle), std::sin(angle));

        for (size_t i = 0; i < n; i += len) {
            std::complex<double> w(1.0, 0.0);

            for (size_t j = 0; j < len / 2; ++j) {
                const auto a = v[i + j];
                const auto b = v[i + j + len / 2] * w;

                v[i + j] = a + b;
                v[i + j + len / 2] = a - b;

                w *= root;
            }
        }
    }
}

double get_max(std::vector<std::complex<double>> &v) {
    double ans = 0;
    for (auto &x : v) {
        ans = std::max(ans, std::abs(x));
    }
    return ans;
}

void hw_transform(std::vector<double> &v) {
    if (v.size() < 2) {
        return;
    }

    for (size_t i = 0; i < v.size(); ++i) {
        const double weight = 0.5 * (1.0 - std::cos(2.0 * std::numbers::pi * i / (v.size() - 1)));
        v[i] *= weight;
    }
}

signed main() {
    std::vector<short> s = decoder();
    size_t n = s.size();

    std::cout << std::fixed << std::setprecision(12);

    for (size_t i = 0; i + BLOCK <= n; i += STEP) {
        std::vector<double> b(s.begin() + i, s.begin() + i + BLOCK);
        hw_transform(b);
        std::vector<std::complex<double>> r(b.begin(), b.end());
        fft(r);
        std::cout << get_max(r) << '\n';
    }
}
