# Практика — День 7
Модульное и интеграционное тестирование: AAA, FakeStorage,
параметризованные тесты, граничные случаи и тестирование JSON-файла.

## Python
cd python_app
python -m pip install -r requirements.txt
python -m pytest -q
Для покрытия: python -m pytest --cov=taskflow --cov-report=term-missing

## C++17
cd cpp_app
cmake -S . -B build
cmake --build build
Запуск тестов: build/test_runner.exe (Windows) или ./build/test_runner (Linux/macOS).
