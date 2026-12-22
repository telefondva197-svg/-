#pragma once
#include "models.hpp"
#include <optional>
#include <string>
#include <vector>

namespace taskflow {

class IStorage {
public:
    virtual ~IStorage() = default;
    virtual bool save_all(const std::vector<Task>& tasks) = 0;
    virtual std::vector<Task> load_all() = 0;
    virtual std::optional<Task> find_by_id(int task_id) = 0;
    virtual bool delete_by_id(int task_id) = 0;
};

class ITaskManager {
public:
    virtual ~ITaskManager() = default;
    virtual Task create_task(const std::string& title,
                             Priority priority = Priority::Normal,
                             const std::vector<std::string>& tags = {}) = 0;
    virtual std::optional<Task> get_by_id(int task_id) const = 0;
    virtual std::vector<Task> get_all() const = 0;
    virtual std::optional<Task> update_task(const Task& task) = 0;
    virtual bool delete_task(int task_id) = 0;
    virtual std::vector<Task> filter_by_tag(const std::string& tag) const = 0;
};

}  // namespace taskflow
