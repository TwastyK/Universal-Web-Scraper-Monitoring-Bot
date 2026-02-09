# Universal Web Scraper & Monitoring Bot 🚀

Мощный инструмент для автоматического сбора и мониторинга заказов с фриланс-бирж (Kwork) и досок объявлений (av.by). 

## ✨ Ключевые фичи
- **Deep Scan Mode**: Обход пагинации через URL и сбор данных со всех страниц.
- **Smart Monitoring**: Фоновое отслеживание новых заказов с мгновенным уведомлением в Telegram.
- **Anti-Detection**: Подключение к уже запущенному экземпляру Chrome (через Debug Port) для обхода систем защиты.
- **Smart Price Extraction**: Умный поиск цен на странице с использованием регулярных выражений.
- **Data Export**: Автоматическое сохранение всех найденных заказов в Excel-отчеты.

## 🛠 Технологии
- Python 3.x
- Selenium (Chrome Driver)
- Pandas (Excel Reporting)
- Telegram Bot API (Requests)

## 🚀 Быстрый старт
1. Запустите Chrome с открытым портом отладки:
   `chrome.exe --remote-debugging-port=9222`
2. Склонируйте репозиторий:
   `git clone https://github.com/TwastyK/Universal-Web-Scraper-Monitoring-Bot.git`
3. Установите зависимости:
   `pip install -r requirements.txt`
4. Настройте `config.py` (используйте `config.py.example`)
5. Запустите: `python main.py`
