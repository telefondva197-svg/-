#pragma once
#include <iosfwd>
#include "manager.hpp"

namespace taskflow {
class CLIController {
public:
    explicit CLIController(TaskManager& manager);
    void run(std::istream& in, std::ostream& out);
private:
    TaskManager& manager_;
    bool execute(const std::string& line, std::ostream& out);
};
}
