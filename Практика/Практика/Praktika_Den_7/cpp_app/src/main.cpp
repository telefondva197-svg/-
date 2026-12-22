#include "cli.hpp"
#include "events.hpp"
#include "storage.hpp"
#include "manager.hpp"
#include <iostream>

int main() {
    try {
        taskflow::EventBus bus;
        taskflow::JsonStorage storage("tasks.json");
        taskflow::TaskManager manager(storage, bus);
        bus.subscribe("task_added", [](const taskflow::Task& t) { std::cout << "[LOG] Добавлена задача #" << t.id << "\n"; });
        bus.subscribe("task_completed", [](const taskflow::Task& t) { std::cout << "[LOG] Выполнена задача #" << t.id << "\n"; });
        bus.subscribe("task_deleted", [](const taskflow::Task& t) { std::cout << "[LOG] Удалена задача #" << t.id << "\n"; });
        taskflow::CLIController cli(manager);
        cli.run(std::cin, std::cout);
    } catch (const std::exception& e) {
        std::cerr << "Критическая ошибка: " << e.what() << "\n";
        return 1;
    }
    return 0;
}
