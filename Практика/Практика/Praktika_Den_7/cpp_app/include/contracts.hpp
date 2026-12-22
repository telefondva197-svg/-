#pragma once
#include <string>
#include <vector>

namespace taskflow {
struct Task {
    int id{};
    std::string title;
    int priority{2};
    bool done{false};
};
class IStorage {
public:
    virtual ~IStorage() = default;
    virtual std::vector<Task> load_all() = 0;
    virtual void save_all(const std::vector<Task>& tasks) = 0;
};
}
