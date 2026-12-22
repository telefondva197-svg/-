#include "events.hpp"
namespace taskflow {
void EventBus::subscribe(const std::string& event, Callback callback) {
    subscribers_[event].push_back(std::move(callback));
}
void EventBus::emit(const std::string& event, const Task& task) const {
    auto it = subscribers_.find(event);
    if (it != subscribers_.end()) {
        for (const auto& callback : it->second) callback(task);
    }
}
}
