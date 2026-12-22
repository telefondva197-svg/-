#pragma once
#include <stdexcept>
#include <string>

namespace taskflow {
class ValidationError : public std::runtime_error { public: using std::runtime_error::runtime_error; };
class TaskNotFoundError : public std::runtime_error { public: using std::runtime_error::runtime_error; };
class StorageError : public std::runtime_error { public: using std::runtime_error::runtime_error; };
}
