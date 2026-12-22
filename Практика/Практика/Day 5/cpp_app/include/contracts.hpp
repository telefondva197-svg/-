#pragma once
#include "models.hpp"
#include <optional>
#include <vector>

namespace taskflow {
class IStorage {
public:
    virtual ~IStorage() = default;
    virtual bool save_all(const std::vector<Task>& tasks) = 0;
    virtual std::vector<Task> load_all() = 0;
    virtual std::optional<Task> find_by_id(int task_id) = 0;
};
}  // namespace taskflow
