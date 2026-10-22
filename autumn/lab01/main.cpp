#include <iostream>
#include <algorithm>
#include <vector>

using namespace std;

signed main() {
    #ifdef LOCAL
        freopen("../input.txt", "r", stdin);
    #endif
    int n, m;
    cin >> n >> m;

    vector<vector<int>> a(n, vector<int>(m));
    vector<vector<int>> dp(n, vector<int>(m));
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < m; ++j) {
            char c;
            cin >> c;
            a[i][j] = c - '0';
        }
    }

    // dp[i][j] это типа наибольший столбец из нулей вверх
    // dp[i][j] это типа dp[i - 1][j] + (a[i][j] == 0)

    for (int j = 0; j < m; ++j) {
        dp[0][j] = (a[0][j] == 0);
    }

    for (int i = 1; i < n; ++i) {
        for (int j = 0; j < m; ++j) {
            if (a[i][j] == 0) {
                dp[i][j] = dp[i - 1][j] + 1;
            } else {
                dp[i][j] = 0;
            }
        }
    }
    
    int ans = 0;

    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < m; ++j) {
            int h = dp[i][j];
            for (int k = j; k >= 0; --k) {
                h = min(h, dp[i][k]);
                ans = max(ans, h * (j - k + 1));
            }
        }
    }

    std::cout << ans << '\n';
}
