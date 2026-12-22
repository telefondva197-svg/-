#pragma once
#include <string>
#include "contracts.hpp"

namespace taskflow {
class JsonStorage : public IStorage {
public:
    explicit JsonStorage(std::string path);
    std::vector<Task> load_all() override;
    void save_all(const std::vector<Task>& tasks) override;
private:
    std::string path_;
};
}
