#include <cstdint>
#include <iostream>
#include <set>
#include <utility>
#include <vector>

const std::int64_t INF_DISTANCE = 1e18;

void Solve() {
    int n;
    int m;
    std::cin >> n >> m;

    int s;
    int f;
    std::cin >> s >> f;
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
    d[s] = 0;

    std::set<std::pair<std::int64_t, int>> q;
    q.insert({d[s], s});

    while (!q.empty()) {
        int v = q.begin()->second;
        q.erase(q.begin());

        for (const auto& [u, w] : g[v]) {
            if (d[u] > d[v] + w) {
                q.erase({d[u], u});
                d[u] = d[v] + w;
                q.insert({d[u], u});
            }
        }
    }

    if (d[f] == INF_DISTANCE) {
        std::cout << "No solution\n";
    } else {
        std::cout << d[f] << '\n';
    }
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    Solve();
    return 0;
}
