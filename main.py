# main.py
import time
import pandas as pd
from engine import ParserEngine, Logger
from database import DBService
import config


def start_monitor():
    Logger.log("UNIVERSAL PARSER v6.1 (Stable Build)", "SUCCESS")

    try:
        print("\nДоступные сайты:")
        sites_list = list(config.SITES.keys())
        for i, site in enumerate(sites_list, 1):
            print(f"{i}. {site}")

        choice = input("\nНомер сайта: ")
        site_key = sites_list[int(choice) - 1]
        bot = ParserEngine(site_key)
    except Exception as e:
        Logger.log(f"Ошибка выбора: {e}", "ERROR")
        return

    while True:
        try:
            print(f"\n--- Меню [{site_key}] ---")
            print("1. Разовый сбор (Глубокий)")
            print("2. Мониторинг")
            print("3. Выход")

            mode = input("Выбор: ")

            if mode == '1':
                bot.press_show_more()
                items = bot.extract_data()
                new_count = 0
                for item in items:
                    if DBService.is_new(item['url']):
                        msg = f"✨ <b>{item['title']}</b>\n💰 <b>{item['price']}</b>\n🔗 {item['url']}"
                        bot.send_tg(msg)
                        new_count += 1

                if items:
                    pd.DataFrame(items).to_excel(f"report_{site_key}.xlsx", index=False)
                    Logger.log(f"Завершено. Новых: {new_count}", "SUCCESS")

            elif mode == '2':
                Logger.log("Запуск мониторинга (5 мин)...", "INFO")
                while True:
                    items = bot.extract_data()
                    for item in items:
                        if DBService.is_new(item['url']):
                            bot.send_tg(f"🔔 <b>НОВОЕ: {item['title']}</b>\n💰 {item['price']}\n{item['url']}")

                    Logger.log("Спим 300 сек...", "INFO")
                    time.sleep(300)
                    bot.driver.refresh()

            elif mode == '3':
                break
        except Exception as e:
            Logger.log(f"Ошибка цикла: {e}", "ERROR")
            time.sleep(5)  # Чтобы не спамило ошибкой при сбое


if __name__ == "__main__":
    start_monitor()