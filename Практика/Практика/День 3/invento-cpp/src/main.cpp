#include <iostream>
#include <string>
#include <vector>
#include "Inventory.h"
#include "SearchModule.h"
#include "AuditModule.h"
#include "FileModule.h"

static void printDevice(const Device& d) {
    std::cout << "[" << d.id << "] " << d.name << " | " << d.department
              << " | Лет: " << d.yearsInUse
              << " | Исправен: " << (d.isWorking ? "Да" : "Нет") << "\n";
}

int main() {
    Inventory inv;
    inv.addDevice("Ноутбук Lenovo", "Бухгалтерия", 4, true);
    inv.addDevice("Принтер HP", "Отдел кадров", 7, false);
    inv.addDevice("Сканер Canon", "Бухгалтерия", 2, true);
    inv.addDevice("Монитор Dell", "ИТ-отдел", 6, true);

    int choice = -1;
    while (choice != 0) {
        std::cout << "\n=== InventoCPP ===\n"
                  << "1. Показать все | 2. Поиск | 3. Аудит износа | 4. Сохранить в файл | 5. Загрузить из файла | 0. Выход\n"
                  << "Выбор: ";
        if (!(std::cin >> choice)) {
            std::cin.clear();
            std::cin.ignore(10000, '\n');
            std::cout << "Ошибка: введите число.\n";
            continue;
        }
        std::cin.ignore(10000, '\n');

        if (choice == 1) {
            for (const auto& d : inv.getAll()) {
                printDevice(d);
            }
        } else if (choice == 2) {
            std::cout << "1 - по отделу | 2 - только неисправные. Выбор: ";
            int sub = 0;
            std::cin >> sub;
            std::cin.ignore(10000, '\n');

            if (sub == 1) {
                std::cout << "Введите отдел: ";
                std::string dept;
                std::getline(std::cin, dept);
                auto found = SearchModule::findByDepartment(inv.getAll(), dept);
                if (found.empty()) {
                    std::cout << "Ничего не найдено.\n";
                } else {
                    for (const auto& d : found) printDevice(d);
                }
            } else if (sub == 2) {
                auto broken = SearchModule::getBrokenDevices(inv.getAll());
                if (broken.empty()) {
                    std::cout << "Неисправного оборудования нет.\n";
                } else {
                    for (const auto& d : broken) printDevice(d);
                }
            } else {
                std::cout << "Неизвестный подпункт.\n";
            }
        } else if (choice == 3) {
            const auto& all = inv.getAll();
            int total = AuditModule::countForWriteOff(all);
            std::cout << "Всего устройств: " << all.size()
                      << ", к списанию: " << total << "\n";
            for (const auto& d : all) {
                if (AuditModule::needsReplacement(d)) {
                    printDevice(d);
                }
            }
        } else if (choice == 4) {
            std::string filename = "devices.txt";
            if (FileModule::saveToFile(inv.getAll(), filename)) {
                std::cout << "Сохранено в " << filename << "\n";
            } else {
                std::cout << "Ошибка: не удалось открыть файл для записи.\n";
            }
        } else if (choice == 5) {
            std::string filename = "devices.txt";
            auto loaded = FileModule::loadFromFile(filename);
            if (loaded.empty()) {
                std::cout << "Файл пуст или не найден.\n";
            } else {
                std::cout << "Загружено " << loaded.size() << " устройств:\n";
                for (const auto& d : loaded) printDevice(d);
            }
        } else if (choice == 0) {
            std::cout << "Выход.\n";
        } else {
            std::cout << "Неизвестная команда.\n";
        }
    }
    return 0;
}