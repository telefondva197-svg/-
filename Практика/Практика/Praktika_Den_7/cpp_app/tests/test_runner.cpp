#include "manager.hpp"
#include "exceptions.hpp"
#include "storage.hpp"
#include <cassert>
#include <cstdio>
#include <iostream>
#include <stdexcept>

class FakeStorage : public taskflow::IStorage {
public:
    std::vector<taskflow::Task> data;
    bool fail{false};
    std::vector<taskflow::Task> load_all() override { return data; }
    void save_all(const std::vector<taskflow::Task>& tasks) override {
        if (fail) throw taskflow::StorageError("simulate_io_error");
        data = tasks;
    }
};

int main() {
    using namespace taskflow;
    int passed = 0;
    auto check = [&](bool condition, const char* name) {
        if (!condition) { std::cerr << "FAIL: " << name << "\n"; return false; }
        std::cout << "PASS: " << name << "\n"; ++passed; return true;
    };
    {
        FakeStorage s; EventBus b; TaskManager m(s, b);
        auto t = m.add_task("First", 1);
        check(t.id == 1 && s.data.size() == 1, "add_and_autosave");
        check(m.total() == 1, "total_count");
        check(m.list_tasks("open").size() == 1, "filter_open");
        m.complete_task(t.id);
        check(m.completed() == 1 && m.list_tasks("done").size() == 1, "complete_and_filter_done");
        m.delete_task(t.id);
        check(m.total() == 0, "delete_task");
    }
    {
        FakeStorage s; EventBus b; TaskManager m(s, b);
        bool thrown = false;
        try { m.add_task(" ", 2); } catch (const ValidationError&) { thrown = true; }
        check(thrown, "reject_empty_title");
    }
    {
        FakeStorage s; EventBus b; TaskManager m(s, b);
        bool thrown = false;
        try { m.add_task("Title", 9); } catch (const ValidationError&) { thrown = true; }
        check(thrown, "reject_bad_priority");
    }
    {
        FakeStorage s; EventBus b; TaskManager m(s, b);
        bool thrown = false;
        try { m.complete_task(404); } catch (const TaskNotFoundError&) { thrown = true; }
        check(thrown, "missing_task_throws");
    }
    {
        FakeStorage s; EventBus b; TaskManager m(s, b);
        bool thrown = false;
        try { m.delete_task(-5); } catch (const ValidationError&) { thrown = true; }
        check(thrown, "reject_nonpositive_id");
    }
    {
        FakeStorage s; EventBus b; TaskManager m(s, b);
        bool thrown = false;
        try { m.list_tasks("invalid"); } catch (const ValidationError&) { thrown = true; }
        check(thrown, "reject_invalid_filter");
    }
    {
        FakeStorage s; s.fail = true; EventBus b; TaskManager m(s, b);
        bool thrown = false;
        try { m.add_task("Disk error"); } catch (const StorageError&) { thrown = true; }
        check(thrown, "storage_failure_propagates");
    }
    {
        const std::string path = "taskflow_test_temp.json";
        JsonStorage storage(path); EventBus bus; TaskManager manager(storage, bus);
        manager.add_task("Saved task", 3);
        JsonStorage readback(path);
        auto loaded = readback.load_all();
        check(loaded.size() == 1 && loaded[0].title == "Saved task", "json_integration_round_trip");
        std::remove(path.c_str());
    }
    std::cout << passed << " checks passed\n";
    return passed == 12 ? 0 : 1;
}
