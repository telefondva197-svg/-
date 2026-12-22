#include "storage.hpp"
#include "exceptions.hpp"
#include <fstream>
#include <regex>
#include <sstream>

namespace taskflow {
JsonStorage::JsonStorage(std::string path) : path_(std::move(path)) {}

std::vector<Task> JsonStorage::load_all() {
    std::ifstream in(path_);
    if (!in.good()) return {};
    std::stringstream buffer;
    buffer << in.rdbuf();
    const std::string json = buffer.str();
    std::vector<Task> tasks;
    // Формат файла создается этим приложением; регулярное выражение читает его записи.
    const std::regex item(R"REGEX(\{\s*"id"\s*:\s*(\d+)\s*,\s*"title"\s*:\s*"((?:[^"\\]|\\.)*)"\s*,\s*"priority"\s*:\s*(\d+)\s*,\s*"done"\s*:\s*(true|false)\s*\})REGEX");
    for (std::sregex_iterator i(json.begin(), json.end(), item), end; i != end; ++i) {
        std::string title = (*i)[2].str();
        std::string decoded;
        for (std::size_t n = 0; n < title.size(); ++n) {
            if (title[n] == '\\' && n + 1 < title.size()) {
                ++n;
                decoded += title[n] == 'n' ? '\n' : title[n];
            } else decoded += title[n];
        }
        tasks.push_back({std::stoi((*i)[1]), decoded, std::stoi((*i)[3]), (*i)[4] == "true"});
    }
    if (json.find('{') != std::string::npos && tasks.empty())
        throw StorageError("Поврежденный или неподдерживаемый JSON");
    return tasks;
}

void JsonStorage::save_all(const std::vector<Task>& tasks) {
    std::ofstream out(path_ + ".tmp", std::ios::trunc);
    if (!out) throw StorageError("Не удалось открыть файл для записи");
    out << "[\n";
    for (std::size_t i = 0; i < tasks.size(); ++i) {
        const auto& t = tasks[i];
        std::string title;
        for (char c : t.title) {
            if (c == '\\' || c == '"') title += '\\';
            if (c == '\n') title += "\\n";
            else title += c;
        }
        out << "  {\"id\": " << t.id << ", \"title\": \"" << title
            << "\", \"priority\": " << t.priority << ", \"done\": "
            << (t.done ? "true" : "false") << "}";
        if (i + 1 != tasks.size()) out << ",";
        out << "\n";
    }
    out << "]\n";
    out.close();
    if (!out) throw StorageError("Ошибка при записи файла");
    std::remove(path_.c_str());
    if (std::rename((path_ + ".tmp").c_str(), path_.c_str()) != 0)
        throw StorageError("Не удалось заменить файл хранилища");
}
}
