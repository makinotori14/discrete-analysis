#include <iostream>
#include <vector>
#include <algorithm>
#include <stdexcept>

#define int long long

struct Segment {
    int l;
    int r;
    int id;

    bool operator<(const Segment& other) {
        return l < other.l;
    }
};

signed main() {
    #ifdef LOCAL
        freopen("../input.txt", "r", stdin);
    #endif

    int n;
    std::cin >> n;
    int rb = 0;

    std::vector<Segment> a;

    std::vector<Segment> ans_vec;

    for (int i = 0; i < n; ++i) {
        int l, r;
        std::cin >> l >> r;
        a.push_back({l, r, i});
    }

    int m;
    std::cin >> m;

    if (m == 0) {
        throw;
    }

    std::sort(a.begin(), a.end());

    int i = 0;
    while (rb < m && i < n) {
        int mx = -1e18;
        int chosen = -1;
        while (i < n && a[i].l <= rb) {
            if (a[i].r > mx) {
                mx = a[i].r;
                chosen = i;
            }
            ++i;
        }
        if (mx <= rb) {
            std::cout << 0 << '\n';
            return 0;
        } else {
            ans_vec.push_back(a[chosen]);
            rb = mx;
        }
    }
    if (rb < m) {
        std::cout << 0 << '\n';
        return 0;
    }
    std::sort(ans_vec.begin(), ans_vec.end(), [](Segment a, Segment b) {
        return a.id < b.id;       
    });
    std::cout << ans_vec.size() << '\n';
    for (auto seg : ans_vec) {
        std::cout << seg.l << ' ' << seg.r << '\n';
    }
    return 0;
}
