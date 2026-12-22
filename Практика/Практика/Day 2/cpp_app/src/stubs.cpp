#include "contracts.hpp"
#include <algorithm>
#include <iostream>
#include <utility>

namespace taskflow {

class TaskManagerStub final : public ITaskManager {
public:
    TaskManagerStub() {
        tasks_.push_back(Task{1, "Подготовить отчёт", Priority::High, false,
                              {"учёба", "важное"}});
        tasks_.push_back(Task{2, "Отправить письмо", Priority::Normal, true,
                              {"работа"}});
    }

    Task create_task(const std::string& title, Priority priority,
                     const std::vector<std::string>& tags) override {
        return Task{999, title, priority, false, tags};  // фиктивный ID для заглушки
    }

    std::optional<Task> get_by_id(int task_id) const override {
        const auto it = std::find_if(tasks_.begin(), tasks_.end(),
            [task_id](const Task& task) { return task.id == task_id; });
        if (it == tasks_.end()) return std::nullopt;
        return *it;
    }

    std::vector<Task> get_all() const override { return tasks_; }

    std::optional<Task> update_task(const Task& task) override {
        return get_by_id(task.id).has_value() ? std::optional<Task>{task} : std::nullopt;
    }

    bool delete_task(int task_id) override { return get_by_id(task_id).has_value(); }

    std::vector<Task> filter_by_tag(const std::string& tag) const override {
        std::vector<Task> result;
        for (const auto& task : tasks_) {
            if (std::find(task.tags.begin(), task.tags.end(), tag) != task.tags.end())
                result.push_back(task);
        }
        return result;
    }

private:
    std::vector<Task> tasks_;
};

}  // namespace taskflow

int main() {
    taskflow::TaskManagerStub manager;
    for (const auto& task : manager.get_all())
        std::cout << "#" << task.id << ": " << task.title << '\n';
    std::cout << "Задач с тегом 'работа': " << manager.filter_by_tag("работа").size() << '\n';
    return 0;
}
