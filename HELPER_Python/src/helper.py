import os, re, sys, time, csv, threading, queue, ctypes
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import pytesseract
if os.getenv('TESSERACT_CMD'):
    pytesseract.pytesseract.tesseract_cmd = os.getenv('TESSERACT_CMD')
import win32gui, win32ui, win32con
from ctypes import wintypes

APP_NAME = "HELPER"
BASE_DIR = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "HELPER"
EVIDENCE_DIR = BASE_DIR / "evidence"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

RULES = [
("3.1","Читы и нечестное преимущество","Бан на 30 дней; повторно — бессрочно",
 ["x-ray","xray","esp","killaura","kill aura","fly hack","speed hack","autototem","автокликер","читы","чит-клиент","киллаура","х-ray"],
 "Запрещены читы и функции, дающие нечестное преимущество. Оптимизация FPS, шейдеры и обычное изменение интерфейса допустимы, если не раскрывают скрытую информацию."),
("3.2","Дюпы и эксплуатация ошибок","Изъятие ценностей и бан на 14–30 дней",
 ["дюп","дюпнул","размножение предметов","баг на дюп","дюпаю"],
 "Запрещено использовать ошибки для размножения предметов или накрутки экономики. Обнаружив ошибку, прекратите её использовать и сообщите в тикет."),
("3.3","Намеренная перегрузка или краш сервера","Бессрочный бан",
 ["крашер","краш сервера","лаг-машина","лаг машина","чанк-бомба","чанк бомба"],
 "Запрещены конструкции и действия, созданные для намеренной перегрузки или краша сервера."),
("3.3.1","Чрезмерная нагрузка от механизмов","При отказе исправить — пункт 3.3",
 ["чрезмерная нагрузка","оптимизировать ферму","нагрузка от фермы"],
 "Обычные фермы и механизмы разрешены. При чрезмерной нагрузке администрация может потребовать оптимизацию."),
("3.4","Обход действующего бана","Бессрочная блокировка задействованных аккаунтов",
 ["обход бана","обходить бан","бан обойти","с другого аккаунта после бана"],
 "Запрещено продолжать игру с другого аккаунта в обход действующего бана."),
("3.5","Краш клиента другого игрока","Бан на 7–30 дней",
 ["краш клиента","вылет клиента","залагать клиент","зависание клиента"],
 "Запрещено намеренно использовать ошибки механик, чтобы вызвать зависание или краш клиента другого игрока."),
("4.1","Оскорбления и токсичное общение","Предупреждение или мут на 1–72 часа",
 ["заткнись","идиот","дебил","тупой","оскорб","унижа","трав","мразь","ублюд"],
 "Общайтесь уважительно. Запрещены оскорбления, унижение, намеренное разжигание конфликтов и навязчивое преследование."),
("4.2","Реальные угрозы и организованная травля","Бессрочный бан",
 ["убью тебя","найду тебя","угрожаю расправой","травля","шантаж"],
 "Запрещены угрозы реальной жизни и здоровью, шантаж вне игры и систематическая адресная или организованная травля."),
("4.3","Разглашение личных данных","Бессрочный бан",
 ["мой адрес","номер телефона","паспорт","слив данных","личный ip","домашний адрес"],
 "Запрещено без согласия раскрывать чужие личные данные, включая адреса, телефоны, документы и личные IP."),
("4.4","Разжигание ненависти","Мут от 24 часов до бана на 30 дней",
 ["национальност","религи","расист","ненавист","нацист","свастик"],
 "Запрещено разжигание ненависти и унижение по личным признакам, а также символика, призывающая к ненависти."),
("4.5","Спам и несогласованная реклама","Мут на 1–72 часа",
 ["заходи на сервер","реклама сервера","купите у меня","спам","аааааааа","подписывайтесь"],
 "Запрещено засорять чат повторениями, массовыми упоминаниями, бессмысленными символами и рекламой без согласования."),
("4.6","Выдача себя за администрацию","Бан до 7 дней; возможна смена ника",
 ["я админ","я администрация","я модератор","от имени администрации","сотрудник hopneo"],
 "Нельзя выдавать себя за сотрудника HopNeo или говорить от имени администрации без полномочий."),
("4.7","Недопустимый сексуальный или шок-контент","Мут или бан до 7 дней и удаление контента",
 ["порно","порнограф","нюдс","эротик"],
 "Запрещены порнография, откровенный сексуальный контент и шокирующие изображения в игровых материалах."),
("4.8","Клевета","Предупреждение или мут на 1–72 часа",
 ["он читер","он дюпер","админ берет взятки","слил данные","обманул на деньги"],
 "Запрещены заведомо ложные обвинения игроков или сотрудников. Подозрения следует отправлять через тикет с доказательствами."),
("4.9","Обход мута","Мут на 7 дней по IP",
 ["обход мута","с другого аккаунта пока мут","мут обойти"],
 "Запрещено писать в чат и личные сообщения с другого аккаунта, пока действует мут."),
("4.10","Запрещённые формы построек","Снос постройки и бан на 1 день",
 ["постройка свастики","построил свастику","постройка полового органа"],
 "Запрещены постройки в форме половых органов и свастики.")
]

def answer_for(question):
    q = question.lower()
    for rid, title, penalty, keys, explanation in RULES:
        if any(k in q for k in keys):
            return f"По пункту {rid} («{title}»): {explanation}\nНаказание по правилам: {penalty}\n\nЕсли ситуация неоднозначная, передайте её администрации через тикет."
    if any(x in q for x in ("разреш", "можно ли", "можно")):
        return "Чтобы ответить точно, нужно понять, о каком действии или предмете идёт речь. Уточните детали и сверьте их с пунктами 3.1–4.10. Если случай спорный — обратитесь в тикет."
    return "Не удалось уверенно сопоставить вопрос с конкретным пунктом 3.1–4.10. Уточните формулировку или передайте вопрос администрации через тикет."

def find_minecraft_window():
    found = []
    def cb(hwnd, _):
        if not win32gui.IsWindowVisible(hwnd):
            return
        title = win32gui.GetWindowText(hwnd).lower()
        if title and any(s in title for s in ("minecraft", "lunar client", "badlion")):
            found.append(hwnd)
    win32gui.EnumWindows(cb, None)
    return found[0] if found else None

def capture_window(hwnd):
    # PrintWindow captures the selected window rather than the desktop.
    left, top, right, bottom = win32gui.GetWindowRect(hwnd)
    width, height = right-left, bottom-top
    if width < 100 or height < 100:
        return None
    hwnd_dc = win32gui.GetWindowDC(hwnd)
    src = win32ui.CreateDCFromHandle(hwnd_dc)
    mem = src.CreateCompatibleDC()
    bmp = win32ui.CreateBitmap()
    bmp.CreateCompatibleBitmap(src, width, height)
    mem.SelectObject(bmp)
    result = ctypes.windll.user32.PrintWindow(hwnd, mem.GetSafeHdc(), 2)
    if result != 1:
        result = ctypes.windll.user32.PrintWindow(hwnd, mem.GetSafeHdc(), 0)
    if result != 1:
        mem.DeleteDC(); src.DeleteDC(); win32gui.ReleaseDC(hwnd, hwnd_dc)
        win32gui.DeleteObject(bmp.GetHandle())
        return None
    info = bmp.GetInfo()
    bits = bmp.GetBitmapBits(True)
    img = Image.frombuffer("RGB", (info["bmWidth"], info["bmHeight"]), bits, "raw", "BGRX", 0, 1)
    mem.DeleteDC(); src.DeleteDC(); win32gui.ReleaseDC(hwnd, hwnd_dc)
    win32gui.DeleteObject(bmp.GetHandle())
    return img

def detect_player(line):
    """Извлекает ник только из распознанной строки чата."""
    line = re.sub(r"§[0-9a-fk-or]", "", line, flags=re.I).strip()

    # Формат: <Player> сообщение
    m = re.match(
        r"^\s*<([A-Za-zА-Яа-яЁё0-9_]{2,24})>\s*(.+)$",
        line
    )
    if m:
        return m.group(1)

    # Форматы: [VIP] Player: сообщение
    #           Player » сообщение
    #           Player: сообщение
    m = re.match(
        r"^\s*(?:\[[^\]]{1,20}\]\s*)*"
        r"([A-Za-zА-Яа-яЁё0-9_]{2,24})"
        r"\s*(?::|»|›|：)\s*(.+)$",
        line
    )
    if m:
        return m.group(1)

    return "Не определён"


def get_ocr_lines(img):
    """Возвращает отдельные строки OCR и координаты каждой строки."""
    data = pytesseract.image_to_data(
        img,
        lang="rus+eng",
        config="--psm 6",
        output_type=pytesseract.Output.DICT
    )

    grouped = {}

    for i, word in enumerate(data["text"]):
        word = word.strip()
        if not word:
            continue

        try:
            confidence = float(data["conf"][i])
        except (ValueError, TypeError):
            confidence = -1

        if confidence < 15:
            continue

        key = (
            data["block_num"][i],
            data["par_num"][i],
            data["line_num"][i]
        )

        x = data["left"][i]
        y = data["top"][i]
        w = data["width"][i]
        h = data["height"][i]

        if key not in grouped:
            grouped[key] = {
                "words": [],
                "left": x,
                "top": y,
                "right": x + w,
                "bottom": y + h
            }

        item = grouped[key]
        item["words"].append(word)
        item["left"] = min(item["left"], x)
        item["top"] = min(item["top"], y)
        item["right"] = max(item["right"], x + w)
        item["bottom"] = max(item["bottom"], y + h)

    result = []

    for item in grouped.values():
        result.append({
            "text": " ".join(item["words"]),
            "left": item["left"],
            "top": item["top"],
            "right": item["right"],
            "bottom": item["bottom"]
        })

    return sorted(result, key=lambda x: (x["top"], x["left"]))

class HelperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("HELPER — HopNeo Moderation Assistant")
        self.root.geometry("1040x760")
        self.root.minsize(900, 650)
        self.root.configure(bg="#0b1220")
        self.events = queue.Queue()
        self.running = False
        self.worker = None
        self.last_text = ""
        self.last_hit_key = {}
        self.last_image = None
        self.setup_style()
        self.build_ui()
        self.root.after(200, self.process_queue)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#0b1220")
        style.configure("Panel.TFrame", background="#111c2e")
        style.configure("TLabel", background="#0b1220", foreground="#e5edf8", font=("Segoe UI", 10))
        style.configure("Muted.TLabel", background="#0b1220", foreground="#91a4bd", font=("Segoe UI", 9))
        style.configure("Title.TLabel", background="#0b1220", foreground="#f2f7ff", font=("Segoe UI", 23, "bold"))
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=9)
        style.map("TButton", background=[("active","#2563eb")])
        style.configure("Treeview", background="#111c2e", foreground="#e5edf8", fieldbackground="#111c2e", rowheight=28)
        style.configure("Treeview.Heading", background="#1c2b42", foreground="#e5edf8", font=("Segoe UI",9,"bold"))
        style.configure("TEntry", fieldbackground="#17243a", foreground="#e5edf8")

    def build_ui(self):
        outer = ttk.Frame(self.root, padding=22); outer.pack(fill="both", expand=True)
        head = ttk.Frame(outer); head.pack(fill="x")
        ttk.Label(head, text="HELPER", style="Title.TLabel").pack(side="left")
        ttk.Label(head, text="HOPNEO  /  MODERATION ASSISTANT", style="Muted.TLabel").pack(side="left", padx=18, pady=(12,0))
        self.status = ttk.Label(outer, text="●  Мониторинг остановлен", style="Muted.TLabel")
        self.status.pack(anchor="w", pady=(8,14))
        actions = ttk.Frame(outer); actions.pack(fill="x", pady=(0,16))
        self.start_btn = ttk.Button(actions, text="▶  Начать мониторинг", command=self.toggle_monitor); self.start_btn.pack(side="left")
        ttk.Button(actions, text="Открыть папку доказательств", command=self.open_evidence).pack(side="left", padx=10)
        ttk.Label(actions, text="Анализируется только окно Minecraft", style="Muted.TLabel").pack(side="right", pady=8)
        body = ttk.Panedwindow(outer, orient="horizontal"); body.pack(fill="both", expand=True)
        left = ttk.Frame(body, style="Panel.TFrame", padding=12); right = ttk.Frame(body, style="Panel.TFrame", padding=12)
        body.add(left, weight=3); body.add(right, weight=2)
        ttk.Label(left, text="ОБНАРУЖЕНИЯ  /  ТРЕБУЮТ ПРОВЕРКИ").pack(anchor="w", pady=(0,10))
        self.tree = ttk.Treeview(left, columns=("rule","player","time"), show="headings", height=14)
        self.tree.heading("rule", text="Правило / событие"); self.tree.heading("player", text="Игрок")
        self.tree.heading("time", text="Время")
        self.tree.column("rule", width=280); self.tree.column("player", width=120); self.tree.column("time", width=120)
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", self.open_selected)
        self.preview = ttk.Label(left, text="Выберите событие и откройте его скриншот двойным щелчком.", style="Muted.TLabel")
        self.preview.pack(anchor="w", pady=(10,0))
        ttk.Label(right, text="ВОПРОС ПО ПРАВИЛАМ").pack(anchor="w", pady=(0,10))
        self.question = tk.Text(right, height=4, bg="#17243a", fg="#e5edf8", insertbackground="white", relief="flat", wrap="word")
        self.question.pack(fill="x")
        ttk.Button(right, text="Найти ответ и сохранить скриншот", command=self.ask_question).pack(fill="x", pady=10)
        self.answer = tk.Text(right, height=13, bg="#17243a", fg="#dbeafe", insertbackground="white", relief="flat", wrap="word")
        self.answer.pack(fill="both", expand=True)
        ttk.Button(right, text="Копировать ответ", command=self.copy_answer).pack(fill="x", pady=(10,0))
        ttk.Label(outer, text="HELPER — автоматическая подсказка. Совпадение OCR не доказывает нарушение; решение принимает модератор.", style="Muted.TLabel").pack(anchor="w", pady=(14,0))

    def toggle_monitor(self):
        if self.running:
            self.running = False
            self.start_btn.configure(text="▶  Начать мониторинг")
            self.status.configure(text="●  Остановка мониторинга…")
        else:
            self.running = True
            self.start_btn.configure(text="■  Остановить мониторинг")
            self.status.configure(text="●  Поиск окна Minecraft…")
            self.worker = threading.Thread(target=self.monitor_loop, daemon=True)
            self.worker.start()

    
def monitor_loop(self):
    try:
        pytesseract.get_tesseract_version()
    except Exception as e:
        self.events.put(("status", f"OCR не найден: {e}"))
        self.running = False
        self.events.put(("stopped", None))
        return

    while self.running:
        hwnd = find_minecraft_window()

        if not hwnd:
            self.events.put(("status", "● Ожидание окна Minecraft / Lunar / Badlion…"))
            time.sleep(2)
            continue

        try:
            img = capture_window(hwnd)

            if img is None:
                self.events.put(("status", "● Не удалось захватить окно Minecraft"))
                time.sleep(2)
                continue

            lines = get_ocr_lines(img)

            for line in lines:
                line_text = line["text"].strip()
                normalized = line_text.lower()

                if not line_text:
                    continue

                # Ищем нарушение только внутри конкретной строки
                matched_rule = None

                for rid, title, penalty, keys, explanation in RULES:
                    if any(k in normalized for k in keys):
                        matched_rule = (rid, title)
                        break

                if matched_rule is None:
                    continue

                rid, title = matched_rule

                # Не создаём повторные снимки одной строки
                key = (rid, re.sub(r"\s+", " ", normalized)[:300])
                now = time.time()

                if now - self.last_hit_key.get(key, 0) <= 30:
                    continue

                self.last_hit_key[key] = now

                # Определяем ник из этой же строки
                player = detect_player(line_text)

                # Обрезаем изображение до строки OCR
                padding_x = 12
                padding_y = 6

                left = max(0, line["left"] - padding_x)
                top = max(0, line["top"] - padding_y)
                right = min(img.width, line["right"] + padding_x)
                bottom = min(img.height, line["bottom"] + padding_y)

                line_image = img.crop((left, top, right, bottom))

                stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                shot = EVIDENCE_DIR / (
                    f"evidence_{stamp}_{rid.replace('.', '_')}.png"
                )

                # Сохраняем только строку с совпадением
                line_image.save(shot)

                event = {
                    "rule": rid,
                    "title": title,
                    "player": player,
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "shot": str(shot),
                    "text": line_text
                }

                self.events.put(("event", event))

                with open(
                    BASE_DIR / "events.csv",
                    "a",
                    newline="",
                    encoding="utf-8-sig"
                ) as f:
                    csv.writer(f).writerow([
                        event["time"],
                        rid,
                        title,
                        player,
                        line_text,
                        shot
                    ])

            self.events.put((
                "status",
                "● Мониторинг активен — анализируются отдельные строки"
            ))

        except Exception as e:
            self.events.put(("status", f"Ошибка анализа: {e}"))

        time.sleep(2)

    def process_queue(self):
        try:
            while True:
                kind, data = self.events.get_nowait()
                if kind == "status": self.status.configure(text=data)
                elif kind == "stopped":
                    self.start_btn.configure(text="▶  Начать мониторинг")
                elif kind == "event":
                    self.tree.insert("", "end", values=(f"Проверить · {data['rule']} — {data['title']}", data["player"], data["time"]), tags=(data["shot"],))
                    self.preview.configure(text=f"Игрок: {data['player']}  |  Снимок: {Path(data['shot']).name}")
        except queue.Empty:
            pass
        self.root.after(200, self.process_queue)

    def ask_question(self):
        q = self.question.get("1.0","end").strip()
        if not q:
            messagebox.showinfo("HELPER","Введите вопрос по правилам."); return
        self.answer.delete("1.0","end"); self.answer.insert("1.0",answer_for(q))
        hwnd = find_minecraft_window()
        if hwnd:
            try:
                img = capture_window(hwnd)
                if img:
                    shot = EVIDENCE_DIR / f"question_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.png"
                    img.save(shot)
                    self.events.put(("event", {"rule":"ВОПРОС","title":"Снимок контекста вопроса","player":"—","time":datetime.now().strftime("%H:%M:%S"),"shot":str(shot),"text":q}))
            except Exception:
                pass

    def copy_answer(self):
        text = self.answer.get("1.0","end").strip()
        if text:
            self.root.clipboard_clear(); self.root.clipboard_append(text); self.root.update()
            self.status.configure(text="●  Ответ скопирован в буфер обмена")

    def open_evidence(self):
        os.startfile(str(EVIDENCE_DIR))

    def open_selected(self, _=None):
        item = self.tree.focus()
        if not item: return
        tags = self.tree.item(item,"tags")
        if tags and Path(tags[0]).exists(): os.startfile(tags[0])

    def close(self):
        self.running = False
        self.root.after(100, self.root.destroy)

def main():
    root = tk.Tk()
    app = HelperApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
