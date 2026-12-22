#pragma once
#include "contracts.hpp"
#include <filesystem>

namespace taskflow {
class CsvStorage final : public IStorage {
public:
    explicit CsvStorage(std::filesystem::path filepath);
    bool save_all(const std::vector<Task>& tasks) override;
    std::vector<Task> load_all() override;
    std::optional<Task> find_by_id(int task_id) override;

private:
    std::filesystem::path filepath_;
    std::filesystem::path backup_path() const;
};
}  // namespace taskflow
