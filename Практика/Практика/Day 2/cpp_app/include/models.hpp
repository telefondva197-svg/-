#pragma once
#include <string>
#include <vector>

namespace taskflow {

enum class Priority : int { Low = 1, Normal = 2, High = 3, Urgent = 4 };
enum class TaskStatus { Open, Done };

struct Task {
    int id{};
    std::string title;
    Priority priority{Priority::Normal};
    bool is_done{false};
    std::vector<std::string> tags;

    TaskStatus status() const noexcept {
        return is_done ? TaskStatus::Done : TaskStatus::Open;
    }
};

}  // namespace taskflow
