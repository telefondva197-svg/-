#include "storage.hpp"
#include "exceptions.hpp"

#include <filesystem>
#include <iostream>
#include <vector>

int main() {
    try {
        const std::filesystem::path file = "data/tasks.csv";
        taskflow::CsvStorage storage(file);
        const std::vector<taskflow::Task> sample{
            {1, "Проверить CSV; кавычки \" и перенос", 3, false, {"практика", "C++|17"}},
            {2, "Сохранить отчёт", 2, true, {"учёба"}},
            {3, "Кириллица: ёжик", 1, false, {"тест"}},
        };
        storage.save_all(sample);
        const auto restored = storage.load_all();
        if (restored.size() != sample.size()) {
            std::cerr << "Ошибка проверки: количество задач не совпало\n";
            return 1;
        }
        std::cout << "Сохранено и восстановлено задач: " << restored.size() << '\n';
        for (const auto& task : restored)
            std::cout << "#" << task.id << ": " << task.title << '\n';
        if (const auto found = storage.find_by_id(2); found.has_value())
            std::cout << "Найдена задача #2: " << found->title << '\n';
        return 0;
    } catch (const taskflow::StorageError& error) {
        std::cerr << "StorageError: " << error.what() << '\n';
        return 2;
    }
}
