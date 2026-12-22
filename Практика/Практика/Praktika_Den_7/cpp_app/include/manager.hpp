#pragma once
#include <vector>
#include "contracts.hpp"
#include "events.hpp"

namespace taskflow {
class TaskManager {
public:
    TaskManager(IStorage& storage, EventBus& bus);
    Task add_task(const std::string& title, int priority = 2);
    Task complete_task(int id);
    Task delete_task(int id);
    std::vector<Task> list_tasks(const std::string& status = "all") const;
    int total() const;
    int completed() const;
private:
    IStorage& storage_;
    EventBus& bus_;
    std::vector<Task> tasks_;
    int next_id_{1};
    Task& find_task(int id);
    void autosave(const Task&);
};
}
