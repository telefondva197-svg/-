#include "cli.hpp"
#include "exceptions.hpp"
#include <iostream>
#include <sstream>

namespace taskflow {
CLIController::CLIController(TaskManager& manager) : manager_(manager) {}
bool CLIController::execute(const std::string& line, std::ostream& out) {
    std::istringstream input(line);
    std::string command;
    input >> command;
    if (command.empty()) return true;
    try {
        if (command == "exit") return false;
        if (command == "add") {
            std::string title;
            std::getline(input, title);
            int priority = 2;
            auto pos = title.find_last_of(' ');
            if (pos != std::string::npos) {
                try {
                    int candidate = std::stoi(title.substr(pos + 1));
                    if (candidate >= 1 && candidate <= 3) {
                        priority = candidate;
                        title = title.substr(0, pos);
                    }
                } catch (...) {}
            }
            Task t = manager_.add_task(title, priority);
            out << "Добавлена задача #" << t.id << ": " << t.title << "\n";
        } else if (command == "list" || command == "filter") {
            std::string status = "all";
            if (command == "filter") input >> status;
            auto tasks = manager_.list_tasks(status);
            if (tasks.empty()) out << "Список задач пуст\n";
            else {
                out << "ID | Статус | Приоритет | Название\n";
                for (const auto& t : tasks)
                    out << t.id << " | " << (t.done ? "готово" : "открыта")
                        << " | " << t.priority << " | " << t.title << "\n";
            }
        } else if (command == "done" || command == "del") {
            int id;
            if (!(input >> id)) throw ValidationError("Укажите ID");
            Task t = command == "done" ? manager_.complete_task(id) : manager_.delete_task(id);
            out << "Задача #" << t.id << (command == "done" ? " завершена\n" : " удалена\n");
        } else if (command == "stats") {
            out << "Всего: " << manager_.total() << " | Выполнено: " << manager_.completed()
                << " | Открыто: " << manager_.total() - manager_.completed() << "\n";
        } else out << "Неизвестная команда\n";
    } catch (const std::exception& e) { out << "Ошибка: " << e.what() << "\n"; }
    return true;
}
void CLIController::run(std::istream& in, std::ostream& out) {
    out << "TaskFlow. Команды: add, list, done, del, stats, filter, exit\n";
    std::string line;
    while (out << "taskflow> " && std::getline(in, line))
        if (!execute(line, out)) break;
}
}
