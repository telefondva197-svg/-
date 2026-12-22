#include "storage.hpp"
#include "exceptions.hpp"

#include <algorithm>
#include <fstream>
#include <sstream>
#include <string>
#include <system_error>
#include <utility>

namespace taskflow {
namespace {

std::string csv_escape(const std::string& value) {
    const bool needs_quotes = value.find_first_of(";\"\r\n") != std::string::npos;
    if (!needs_quotes) return value;
    std::string result = "\"";
    for (char ch : value) {
        if (ch == '"') result += "\"\"";
        else result += ch;
    }
    result += '"';
    return result;
}

std::vector<std::vector<std::string>> parse_csv(std::istream& input) {
    std::vector<std::vector<std::string>> rows;
    std::vector<std::string> row;
    std::string field;
    bool in_quotes = false;
    bool quote_closed = false;
    char ch{};

    while (input.get(ch)) {
        if (in_quotes) {
            if (ch == '"') {
                if (input.peek() == '"') {
                    input.get(ch);
                    field += '"';
                } else {
                    in_quotes = false;
                    quote_closed = true;
                }
            } else {
                field += ch;
            }
            continue;
        }

        if (quote_closed && ch != ';' && ch != '\n' && ch != '\r')
            throw StorageError("Лишние символы после закрывающей кавычки CSV");

        if (ch == '"') {
            if (!field.empty() || quote_closed)
                throw StorageError("Кавычка внутри неэкранированного поля CSV");
            in_quotes = true;
        } else if (ch == ';') {
            row.push_back(field);
            field.clear();
            quote_closed = false;
        } else if (ch == '\n') {
            if (!field.empty() && field.back() == '\r') field.pop_back();
            row.push_back(field);
            rows.push_back(row);
            row.clear();
            field.clear();
            quote_closed = false;
        } else {
            if (ch != '\r') field += ch;
        }
    }

    if (in_quotes) throw StorageError("Незакрытая кавычка в CSV");
    if (!field.empty() || !row.empty() || quote_closed) {
        row.push_back(field);
        rows.push_back(row);
    }
    if (input.bad()) throw StorageError("Ошибка чтения CSV-файла");
    return rows;
}

std::string encode_tags(const std::vector<std::string>& tags) {
    std::string result;
    for (std::size_t i = 0; i < tags.size(); ++i) {
        if (i != 0) result += '|';
        for (char ch : tags[i]) {
            if (ch == '\\' || ch == '|') result += '\\';
            result += ch;
        }
    }
    return result;
}

std::vector<std::string> decode_tags(const std::string& encoded) {
    std::vector<std::string> tags;
    std::string current;
    bool escaped = false;
    for (char ch : encoded) {
        if (escaped) {
            current += ch;
            escaped = false;
        } else if (ch == '\\') {
            escaped = true;
        } else if (ch == '|') {
            tags.push_back(current);
            current.clear();
        } else {
            current += ch;
        }
    }
    if (escaped) throw StorageError("Некорректное экранирование списка tags");
    if (!encoded.empty() || !current.empty()) tags.push_back(current);
    return tags;
}

int parse_int(const std::string& value, const char* field_name) {
    try {
        std::size_t consumed = 0;
        const int parsed = std::stoi(value, &consumed);
        if (consumed != value.size()) throw StorageError(std::string("Некорректное поле ") + field_name);
        return parsed;
    } catch (const std::exception&) {
        throw StorageError(std::string("Некорректное целое поле ") + field_name);
    }
}

bool parse_bool(const std::string& value) {
    if (value == "true" || value == "1") return true;
    if (value == "false" || value == "0") return false;
    throw StorageError("Некорректное значение is_done в CSV");
}

}  // namespace

CsvStorage::CsvStorage(std::filesystem::path filepath) : filepath_(std::move(filepath)) {}

std::filesystem::path CsvStorage::backup_path() const {
    return filepath_.parent_path() / "tasks.bak";
}

bool CsvStorage::save_all(const std::vector<Task>& tasks) {
    std::error_code ec;
    if (!filepath_.parent_path().empty())
        std::filesystem::create_directories(filepath_.parent_path(), ec);
    if (ec) throw StorageError("Не удалось создать каталог: " + ec.message());

    // Резервная копия создаётся до замены существующего файла.
    if (std::filesystem::exists(filepath_)) {
        std::filesystem::copy_file(filepath_, backup_path(),
            std::filesystem::copy_options::overwrite_existing, ec);
        if (ec) throw StorageError("Не удалось создать tasks.bak: " + ec.message());
    }

    auto temp_path = filepath_;
    temp_path += ".tmp";
    try {
        std::ofstream out(temp_path, std::ios::binary | std::ios::trunc);
        if (!out.is_open()) throw StorageError("Не удалось открыть временный файл для записи");
        out << "id;title;priority;is_done;tags\n";
        for (const auto& task : tasks) {
            if (task.priority < 1 || task.priority > 4)
                throw StorageError("priority должен быть в диапазоне 1..4");
            out << task.id << ';' << csv_escape(task.title) << ';' << task.priority << ';'
                << (task.is_done ? "true" : "false") << ';'
                << csv_escape(encode_tags(task.tags)) << '\n';
        }
        out.flush();
        if (!out.good()) throw StorageError("Ошибка записи CSV-файла");
        out.close();
        if (!out.good()) throw StorageError("Ошибка закрытия CSV-файла");

        std::filesystem::rename(temp_path, filepath_, ec);
        if (ec) throw StorageError("Не удалось атомарно заменить файл: " + ec.message());
        return true;
    } catch (...) {
        std::filesystem::remove(temp_path, ec);
        throw;
    }
}

std::vector<Task> CsvStorage::load_all() {
    if (!std::filesystem::exists(filepath_)) return {};
    std::ifstream input(filepath_, std::ios::binary);
    if (!input.is_open()) throw StorageError("Не удалось открыть CSV-файл для чтения");

    auto rows = parse_csv(input);
    if (rows.empty()) return {};
    const std::vector<std::string> expected{"id", "title", "priority", "is_done", "tags"};
    if (rows.front() != expected) throw StorageError("Неверный заголовок CSV-файла");

    std::vector<Task> tasks;
    for (std::size_t index = 1; index < rows.size(); ++index) {
        const auto& row = rows[index];
        if (row.size() != 5) throw StorageError("Неверное количество столбцов в CSV, строка " + std::to_string(index + 1));
        Task task;
        task.id = parse_int(row[0], "id");
        task.title = row[1];
        task.priority = parse_int(row[2], "priority");
        if (task.priority < 1 || task.priority > 4) throw StorageError("priority вне диапазона 1..4");
        task.is_done = parse_bool(row[3]);
        task.tags = decode_tags(row[4]);
        tasks.push_back(std::move(task));
    }
    return tasks;
}

std::optional<Task> CsvStorage::find_by_id(int task_id) {
    const auto tasks = load_all();
    const auto it = std::find_if(tasks.begin(), tasks.end(),
        [task_id](const Task& task) { return task.id == task_id; });
    if (it == tasks.end()) return std::nullopt;
    return *it;
}

}  // namespace taskflow
