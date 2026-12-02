#include <algorithm>
#include <iostream>
#include <vector>

const int NO_LEFT_BOUNDARY = -1;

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
            if (matrix[i][j] == 0) {
                dp[i][j] = dp[i - 1][j] + 1;
            } else {
                dp[i][j] = 0;
            }
        }
    }

    int maxArea = 0;

    for (int i = 0; i < n; ++i) {
        std::vector<int> leftBoundary(m);
        std::vector<int> rightBoundary(m);
        std::vector<int> stack;
        for (int j = 0; j < m; ++j) {
            while (!stack.empty() && dp[i][stack.back()] >= dp[i][j]) {
                stack.pop_back();
            }
            if (stack.empty()) {
                leftBoundary[j] = NO_LEFT_BOUNDARY;
            } else {
                leftBoundary[j] = stack.back();
            }
            stack.push_back(j);
        }
        stack.clear();
        for (int j = m - 1; j >= 0; --j) {
            while (!stack.empty() && dp[i][stack.back()] >= dp[i][j]) {
                stack.pop_back();
            }
            if (stack.empty()) {
                rightBoundary[j] = m;
            } else {
                rightBoundary[j] = stack.back();
            }
            stack.push_back(j);
        }
        for (int j = 0; j < m; ++j) {
            maxArea = std::max(maxArea, dp[i][j] * (rightBoundary[j] - leftBoundary[j] - 1));
        }
    }

    std::cout << maxArea << std::endl;
}
