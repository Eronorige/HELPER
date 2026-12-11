# HELPER — Python версия для Windows 11

## Что делает
- Находит видимое окно с заголовком Minecraft, Lunar Client или Badlion.
- Захватывает именно окно игры через Windows PrintWindow, а не весь рабочий стол.
- Распознаёт текст в окне OCR Tesseract (русский + английский).
- Ищет ключевые слова по пунктам 3.1–3.5 и 4.1–4.10.
- Сохраняет скриншоты совпадений и вопросы в `%LOCALAPPDATA%\HELPER\evidence`.
- Показывает предполагаемый ник, если OCR видит формат `ник: сообщение`.
- Формирует ответ на вопрос по правилам и позволяет скопировать его.
- Все совпадения помечаются «Проверить», а не считаются доказанным нарушением.

## Важно
Это эвристический OCR-помощник, не автоматический судья. Контекст важен, распознавание может ошибаться. Не применяйте наказание только на основании совпадения ключевого слова.
Пункт 4.7 в части изображений, а также читы, ESP и X-Ray нельзя надёжно определить по обычному скриншоту/OCR. Нужна отдельная проверка модератором.
Приложение не внедряется в Minecraft, не читает память процесса и не управляет игрой.
Захват через PrintWindow зависит от графического режима клиента. При чёрном изображении используйте оконный/безрамочный режим.

## Tesseract OCR
HELPER.exe упаковывает Python-приложение, но сам движок Tesseract и языковые данные нужно установить отдельно:
1. Установите Tesseract OCR для Windows.
2. Установите языковые данные `rus` и `eng`.
3. Если Tesseract не найден, добавьте его папку в PATH или задайте переменную `TESSERACT_CMD` (например, `C:\Program Files\Tesseract-OCR\tesseract.exe`).
4. При необходимости укажите `TESSDATA_PREFIX` на папку `tessdata`.

## Получение EXE через GitHub Actions
1. Создайте пустой репозиторий GitHub.
2. Загрузите содержимое этой папки в репозиторий, сохранив `.github/workflows/build-windows.yml`.
3. Откройте вкладку **Actions** и запустите workflow **Build HELPER for Windows 11** (или дождитесь запуска после push).
4. Откройте завершённый запуск и скачайте artifact `HELPER-Windows-x64`. Внутри будет `HELPER.exe`.

## Локальная сборка на Windows 11
Установите Python 3.11 x64, затем в PowerShell из папки проекта:
```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pyinstaller --noconfirm --clean HELPER.spec
```
Результат: `dist\HELPER.exe`.

## Запуск из Python без сборки
```powershell
pip install -r requirements.txt
python src\helper.py
```
