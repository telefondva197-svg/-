#include "manager.hpp"
#include "exceptions.hpp"
#include <algorithm>
#include <cctype>

namespace taskflow {
TaskManager::TaskManager(IStorage& storage, EventBus& bus)
    : storage_(storage), bus_(bus), tasks_(storage.load_all()) {
    for (const auto& t : tasks_) next_id_ = std::max(next_id_, t.id + 1);
    bus_.subscribe("task_added", [this](const Task& t) { autosave(t); });
    bus_.subscribe("task_completed", [this](const Task& t) { autosave(t); });
    bus_.subscribe("task_deleted", [this](const Task& t) { autosave(t); });
}
void TaskManager::autosave(const Task&) { storage_.save_all(tasks_); }
Task TaskManager::add_task(const std::string& title, int priority) {
    auto first = title.find_first_not_of(" \t\r\n");
    auto last = title.find_last_not_of(" \t\r\n");
    if (first == std::string::npos || last - first + 1 < 2)
        throw ValidationError("Название должно содержать минимум 2 символа");
    if (priority < 1 || priority > 3) throw ValidationError("Приоритет должен быть 1, 2 или 3");
    Task t{next_id_++, title.substr(first, last - first + 1), priority, false};
    tasks_.push_back(t);
    bus_.emit("task_added", t);
    return t;
}
Task& TaskManager::find_task(int id) {
    if (id <= 0) throw ValidationError("ID должен быть положительным");
    auto it = std::find_if(tasks_.begin(), tasks_.end(), [id](const Task& t) { return t.id == id; });
    if (it == tasks_.end()) throw TaskNotFoundError("Задача не найдена");
    return *it;
}
Task TaskManager::complete_task(int id) {
    Task& t = find_task(id);
    t.done = true;
    Task copy = t;
    bus_.emit("task_completed", copy);
    return copy;
}
Task TaskManager::delete_task(int id) {
    Task& t = find_task(id);
    Task copy = t;
    tasks_.erase(std::remove_if(tasks_.begin(), tasks_.end(),
        [id](const Task& item) { return item.id == id; }), tasks_.end());
    bus_.emit("task_deleted", copy);
    return copy;
}
std::vector<Task> TaskManager::list_tasks(const std::string& status) const {
    if (status != "all" && status != "open" && status != "done")
        throw ValidationError("Фильтр: all, open или done");
    std::vector<Task> result;
    for (const auto& t : tasks_)
        if (status == "all" || (status == "done" && t.done) || (status == "open" && !t.done))
            result.push_back(t);
    return result;
}
int TaskManager::total() const { return static_cast<int>(tasks_.size()); }
int TaskManager::completed() const {
    return static_cast<int>(std::count_if(tasks_.begin(), tasks_.end(), [](const Task& t) { return t.done; }));
}
}
