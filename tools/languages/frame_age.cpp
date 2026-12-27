// Chapter 15. Compare event ages on one monotonic clock.
#include <array>
#include <chrono>
#include <iostream>

using namespace std::chrono_literals;
using Stamp = std::chrono::steady_clock::time_point;

enum class Verdict { invalid, refresh, current };

Verdict check(Stamp captured, Stamp now, std::chrono::milliseconds limit) {
    if (captured > now || limit < 0ms) return Verdict::invalid;
    return now - captured > limit ? Verdict::refresh : Verdict::current;
}

int main() {
    const Stamp now = Stamp{} + 10s;
    struct Case { std::chrono::microseconds age; Verdict expected; };
    const std::array<Case, 5> cases{{
        {140ms, Verdict::refresh}, {20ms, Verdict::current},
        {100ms, Verdict::current}, {100001us, Verdict::refresh},
        {-1us, Verdict::invalid}
    }};
    for (const auto& sample : cases) {
        if (check(now - sample.age, now, 100ms) != sample.expected) return 1;
    }
    std::cout << "5 timestamp checks passed\n";
}
