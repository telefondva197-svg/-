#pragma once
#include <string>
#include <vector>

namespace taskflow {
struct Task {
    int id{};
    std::string title;
    int priority{2};
    bool is_done{false};
    std::vector<std::string> tags;
};
}  // namespace taskflow
