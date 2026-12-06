// Educational C++ version of the single-transaction greedy algorithm.
// Build: g++ -std=c++17 -O2 greedy.cpp -o greedy
// Run:   echo "7 1 5 3 6 4" | ./greedy
#include <iostream>
#include <vector>

struct Result { int buy = -1, sell = -1; double profit = 0.0; };

Result bestTrade(const std::vector<double>& price) {
    Result r;
    int low = 0;  // cheapest earlier day
    for (int i = 1; i < static_cast<int>(price.size()); ++i) {
        double gain = price[i] - price[low];
        if (gain > r.profit) r = {low, i, gain};
        if (price[i] < price[low]) low = i;
    }
    return r;
}

int main() {
    std::vector<double> price;
    for (double x; std::cin >> x;) price.push_back(x);
    Result r = bestTrade(price);
    if (r.buy < 0) std::cout << "No profitable pair\n";
    else std::cout << "buy_index=" << r.buy << " sell_index=" << r.sell << " spread=" << r.profit << "\n";
}
