#pragma once
#include <functional>
#include <string>
#include <unordered_map>
#include <vector>
#include "contracts.hpp"

namespace taskflow {
class EventBus {
public:
    using Callback = std::function<void(const Task&)>;
    void subscribe(const std::string& event, Callback callback);
    void emit(const std::string& event, const Task& task) const;
private:
    std::unordered_map<std::string, std::vector<Callback>> subscribers_;
};
}
