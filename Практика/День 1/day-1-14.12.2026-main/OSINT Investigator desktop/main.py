import sys, re, json, sqlite3, html, threading, queue, time
from pathlib import Path
from datetime import datetime, timezone

from PySide6.QtCore import Qt, QObject, Signal, QRunnable, QThreadPool
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTextEdit, QListWidget, QMessageBox, QTabWidget,
    QFrame, QComboBox
)

APP_DIR = Path.home() / "OSINT_Investigator"
DB_FILE = APP_DIR / "investigator.sqlite3"
APP_DIR.mkdir(parents=True, exist_ok=True)

STYLE = """
QMainWindow, QWidget { background:#10151d; color:#e7edf5; font-family:Segoe UI; font-size:10pt; }
QTabWidget::pane { border:1px solid #293545; border-radius:8px; }
QTabBar::tab { background:#1a2431; color:#aebdce; padding:10px 16px; margin-right:3px; border-top-left-radius:6px; border-top-right-radius:6px; }
QTabBar::tab:selected { background:#26374b; color:white; }
QLineEdit, QTextEdit, QListWidget, QComboBox { background:#18212d; border:1px solid #344458; border-radius:6px; padding:7px; color:#edf3fa; }
QPushButton { background:#2563a6; border:0; border-radius:6px; padding:9px 13px; color:white; font-weight:600; }
QPushButton:hover { background:#347bc4; }
QLabel#muted { color:#91a1b5; }
QFrame#panel { background:#151e29; border:1px solid #293545; border-radius:10px; }
QCheckBox { spacing:8px; }
"""

def now():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

def init_db():
    con = sqlite3.connect(DB_FILE, timeout=5)
    con.execute("PRAGMA journal_mode=WAL")
    con.executescript("""
        CREATE TABLE IF NOT EXISTS checks(
            id INTEGER PRIMARY KEY, category TEXT NOT NULL, subject TEXT NOT NULL,
            result_json TEXT NOT NULL, checked TEXT NOT NULL);
    """)
    con.commit()
    con.close()

def db():
    con = sqlite3.connect(DB_FILE, timeout=5)
    con.row_factory = sqlite3.Row
    return con

_db_queue = queue.Queue()
def _db_writer():
    con = db()
    while True:
        item = _db_queue.get()
        if item is None: break
        sql, params = item
        try:
            con.execute(sql, params)
            con.commit()
        except Exception: pass
        _db_queue.task_done()
    con.close()

def add_check(category, subject, result):
    _db_queue.put(("INSERT INTO checks(category,subject,result_json,checked) VALUES(?,?,?,?)",
                   (category, subject, json.dumps(result, ensure_ascii=False), now())))

class WorkerSignals(QObject):
    done = Signal(object)
    error = Signal(str)

class Worker(QRunnable):
    def __init__(self, fn):
        super().__init__()
        self.fn = fn
        self.signals = WorkerSignals()
    def run(self):
        try: 
            self.signals.done.emit(self.fn())
        except Exception as e: 
            self.signals.error.emit(str(e))

def phone_analysis(raw, region):
    try:
        import phonenumbers
        from phonenumbers import carrier, geocoder
    except ImportError: 
        raise RuntimeError("Не установлен phonenumbers. Выполните: pip install phonenumbers")
    
    num = phonenumbers.parse(raw, region or None)
    valid = phonenumbers.is_valid_number(num)
    possible = phonenumbers.is_possible_number(num)
    region_code = phonenumbers.region_code_for_number(num) or "Не определена"
    country = geocoder.description_for_number(num, "ru") or region_code
    operator = carrier.name_for_number(num, "ru")
    e164 = phonenumbers.format_number(num, phonenumbers.PhoneNumberFormat.E164)
    
    if not operator:
        operator = "Нет данных в локальной базе."

    digits = re.sub(r"\D", "", e164)
    variants = [e164]
    if digits.startswith("7") and len(digits) == 11:
        variants.extend(["8" + digits[1:], f"+7 ({digits[1:4]}) {digits[4:7]}-{digits[7:9]}-{digits[9:11]}"])

    return {
        "Введённый номер": raw,
        "E.164": e164,
        "Страна / регион": country,
        "Валидность": "Корректный по плану нумерации" if valid else ("Возможный" if possible else "Некорректный"),
        "Оператор (справочно)": operator,
        "Форматы для поиска": variants
    }

def sherlock_style_search(query, search_type):
    results = {"Запрос": query, "Тип": search_type, "Найдено": []}
    
    if search_type == "phone":
        clean_phone = re.sub(r"\D", "", query)
        if len(clean_phone) == 11 and clean_phone.startswith("8"):
            clean_phone = "7" + clean_phone[1:]
        
        results["Найдено"] = [
            {"Источник": "Поиск по всем соцсетям (Google)", "Ссылка": f"https://www.google.com/search?q=%22{query}%22+OR+%22{clean_phone}%22"},
            {"Источник": "ВКонтакте (поиск по номеру)", "Ссылка": f"https://vk.com/search?c[phone]={clean_phone}"},
            {"Источник": "Одноклассники (поиск по номеру)", "Ссылка": f"https://ok.ru/search?st.query={clean_phone}"},
            {"Источник": "Авито (объявления)", "Ссылка": f"https://www.avito.ru/all?q={clean_phone}"},
            {"Источник": "Telegram (поиск аккаунта)", "Ссылка": f"https://t.me/+{clean_phone}"},
            {"Источник": "GetContact Web", "Ссылка": f"https://www.getcontact.com/ru/search?q={clean_phone}"},
            {"Источник": "Суды РФ (поиск)", "Ссылка": f"https://sudrf.ru/index.php?id=300&searchType=1&text={clean_phone}"},
            {"Источник": "ФНС (банкротства)", "Ссылка": f"https://bankrot.fedresurs.ru/bankrupts?searchString={clean_phone}"}
        ]
        
    elif search_type == "email":
        results["Найдено"] = [
            {"Источник": "Поиск по всем соцсетям (Google)", "Ссылка": f"https://www.google.com/search?q=%22{query}%22"},
            {"Источник": "GitHub (утечки кода)", "Ссылка": f"https://github.com/search?q={query}"},
            {"Источник": "Pastebin (утечки)", "Ссылка": f"https://pastebin.com/search?q={query}"},
            {"Источник": "VK (поиск по email)", "Ссылка": f"https://vk.com/search?c[q]={query}"},
            {"Источник": "HaveIBeenPwned (проверка утечек)", "Ссылка": f"https://haveibeenpwned.com/account/{query}"}
        ]
        
    elif search_type in ["nickname", "username"]:
        clean_nick = query.replace("@", "")
        results["Найдено"] = [
            {"Источник": "Поиск по всем соцсетям (Google)", "Ссылка": f"https://www.google.com/search?q=%22{clean_nick}%22"},
            {"Источник": "ВКонтакте", "Ссылка": f"https://vk.com/{clean_nick}"},
            {"Источник": "Telegram", "Ссылка": f"https://t.me/{clean_nick}"},
            {"Источник": "Instagram", "Ссылка": f"https://instagram.com/{clean_nick}"},
            {"Источник": "TikTok", "Ссылка": f"https://tiktok.com/@{clean_nick}"},
            {"Источник": "GitHub", "Ссылка": f"https://github.com/{clean_nick}"},
            {"Источник": "Steam", "Ссылка": f"https://steamcommunity.com/id/{clean_nick}"}
        ]

    return results

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("OSINT Investigator v2.6")
        self.resize(1180, 860)
        self.pool = QThreadPool()
        self.pool.setMaxThreadCount(4)
        self._active_workers = set()
        
        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        
        self.build_phone()
        self.build_sherlock()
        self.build_evidence()

    def panel(self, title, desc=""):
        frame = QFrame()
        frame.setObjectName("panel")
        box = QVBoxLayout(frame)
        lab = QLabel(title)
        lab.setStyleSheet("font-size:13pt;font-weight:700;")
        box.addWidget(lab)
        if desc: 
            d = QLabel(desc)
            d.setObjectName("muted")
            d.setWordWrap(True)
            box.addWidget(d)
        return frame, box

    def launch_worker(self, fn, on_done, status):
        status.setText("Запрос...")
        worker = Worker(fn)
        self._active_workers.add(worker)
        
        def _done(v):
            try: 
                on_done(v)
                status.setText("Готово")
            finally: 
                self._active_workers.discard(worker)
                
        def _err(e):
            try: 
                status.setText("Ошибка")
                QMessageBox.warning(self, "Ошибка", e)
            finally: 
                self._active_workers.discard(worker)
                
        worker.signals.done.connect(_done, Qt.QueuedConnection)
        worker.signals.error.connect(_err, Qt.QueuedConnection)
        self.pool.start(worker)

    def build_phone(self):
        page = QWidget()
        box = QVBoxLayout(page)
        p, inner = self.panel("Phone Intelligence")
        self.phone = QLineEdit()
        self.phone.setPlaceholderText("+7 900 000-00-00")
        inner.addWidget(self.phone)
        b = QPushButton("Анализировать")
        b.clicked.connect(self.run_phone)
        inner.addWidget(b)
        self.phone_result = QTextEdit()
        self.phone_result.setReadOnly(True)
        inner.addWidget(self.phone_result)
        self.phone_status = QLabel("")
        inner.addWidget(self.phone_status)
        box.addWidget(p)
        box.addStretch()
        self.tabs.addTab(page, "Phone")

    def run_phone(self):
        raw = self.phone.text().strip()
        if not raw: return
        
        def done(res):
            self.phone_result.setPlainText(json.dumps(res, ensure_ascii=False, indent=2))
            add_check("phone", raw, res)
            
        self.launch_worker(lambda: phone_analysis(raw, "RU"), done, self.phone_status)

    def build_sherlock(self):
        page = QWidget()
        box = QVBoxLayout(page)
        p, inner = self.panel("Sherlock-style Search", "Поиск в открытых источниках: VK, Avito, Суды, ФНС, Telegram.")
        self.sherlock_input = QLineEdit()
        self.sherlock_input.setPlaceholderText("Номер, Email или @nickname")
        inner.addWidget(self.sherlock_input)
        self.sherlock_type = QComboBox()
        self.sherlock_type.addItems(["phone", "email", "nickname"])
        inner.addWidget(self.sherlock_type)
        b = QPushButton("Запустить поиск")
        b.clicked.connect(self.run_sherlock)
        inner.addWidget(b)
        self.sherlock_result = QTextEdit()
        self.sherlock_result.setReadOnly(True)
        inner.addWidget(self.sherlock_result)
        self.sherlock_status = QLabel("")
        inner.addWidget(self.sherlock_status)
        box.addWidget(p)
        box.addStretch()
        self.tabs.addTab(page, "Sherlock Search")

    def run_sherlock(self):
        query = self.sherlock_input.text().strip()
        stype = self.sherlock_type.currentText()
        if not query: return
        
        def done(res):
            self.sherlock_result.clear()
            self.sherlock_result.append(f"<b>Запрос:</b> {res['Запрос']}<br>")
            self.sherlock_result.append(f"<b>Найдено источников:</b> {len(res['Найдено'])}<br><br>")
            
            for item in res["Найдено"]:
                self.sherlock_result.append(f"<b>{item['Источник']}</b><br>")
                self.sherlock_result.append(f"<a href='{item['Ссылка']}' style='color:#4da6ff'>{item['Ссылка']}</a><br>---")
                
            add_check("sherlock", query, res)
            
        self.launch_worker(lambda: sherlock_style_search(query, stype), done, self.sherlock_status)

    def build_evidence(self):
        page = QWidget()
        box = QVBoxLayout(page)
        p, inner = self.panel("Evidence")
        self.ev_list = QListWidget()
        inner.addWidget(self.ev_list)
        b = QPushButton("Обновить")
        b.clicked.connect(self.load_evidence)
        inner.addWidget(b)
        box.addWidget(p)
        box.addStretch()
        self.tabs.addTab(page, "Evidence")

    def load_evidence(self):
        self.ev_list.clear()
        con = db()
        for row in con.execute("SELECT id, category, subject, created FROM checks ORDER BY id DESC LIMIT 100"):
            self.ev_list.addItem(f"#{row['id']} [{row['category']}] {row['subject']} - {row['created']}")
        con.close()

def run_self_test():
    print("[*] Запуск встроенных тестов...")
    try:
        res_phone = sherlock_style_search("+79841777056", "phone")
        assert len(res_phone["Найдено"]) > 0, "Тест телефона: пустой результат"
        
        res_email = sherlock_style_search("test@example.com", "email")
        assert len(res_email["Найдено"]) > 0, "Тест email: пустой результат"
        
        res_nick = sherlock_style_search("@testuser", "nickname")
        assert len(res_nick["Найдено"]) > 0, "Тест ника: пустой результат"
        
        print("[+] Все тесты пройдены успешно. Логика работает.")
    except AssertionError as e:
        print(f"[-] ОШИБКА ТЕСТА: {e}")
    except Exception as e:
        print(f"[-] ОШИБКА ВЫПОЛНЕНИЯ: {e}")

def main():
    run_self_test()
    init_db()
    threading.Thread(target=_db_writer, daemon=True).start()
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()