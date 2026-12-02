#include <algorithm>
#include <cstdint>
#include <iostream>
#include <vector>

const std::int64_t MIN_RIGHT_BOUNDARY = -1e18;

struct TSegment {
    std::int64_t Left;
    std::int64_t Right;
    int Id;

    bool operator<(const TSegment& other) const {
        return Left < other.Left;
    }
};

int main() {
    int n;
    std::cin >> n;
    std::int64_t rb = 0;

    std::vector<TSegment> a;

    std::vector<TSegment> answerSegments;

    for (int i = 0; i < n; ++i) {
        std::int64_t l;
        std::int64_t r;
        std::cin >> l >> r;
        a.push_back({l, r, i});
    }

    std::int64_t m;
    std::cin >> m;

    std::sort(a.begin(), a.end());

    int i = 0;
    while (rb < m && i < n) {
        std::int64_t mx = MIN_RIGHT_BOUNDARY;
        int chosen = -1;
        while (i < n && a[i].Left <= rb) {
            if (a[i].Right > mx) {
                mx = a[i].Right;
                chosen = i;
            }
            ++i;
        }
        if (mx <= rb) {
            std::cout << 0 << std::endl;
            return 0;
        } else {
            answerSegments.push_back(a[chosen]);
            rb = mx;
        }
    }
    if (rb < m) {
        std::cout << 0 << std::endl;
        return 0;
    }
    std::sort(answerSegments.begin(), answerSegments.end(), [](TSegment a, TSegment b) {
        return a.Id < b.Id;
    });
    std::cout << answerSegments.size() << std::endl;
    for (auto seg : answerSegments) {
        std::cout << seg.Left << ' ' << seg.Right << std::endl;
    }
    return 0;
}
