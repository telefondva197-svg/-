cmake_minimum_required(VERSION 3.16)
project(TaskFlow LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_library(taskflow_lib
    src/events.cpp
    src/storage.cpp
    src/manager.cpp
    src/cli.cpp
)
target_include_directories(taskflow_lib PUBLIC include)

add_executable(taskflow src/main.cpp)
target_link_libraries(taskflow PRIVATE taskflow_lib)

add_executable(test_runner tests/test_runner.cpp)
target_link_libraries(test_runner PRIVATE taskflow_lib)
enable_testing()
add_test(NAME taskflow_tests COMMAND test_runner)
