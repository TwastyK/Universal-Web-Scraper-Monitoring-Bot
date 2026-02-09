# engine.py
import requests
import re
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import config


class Logger:
    @staticmethod
    def log(message, type="INFO"):
        icons = {"INFO": "ℹ️", "ERROR": "🚨", "SUCCESS": "✅", "WARN": "⚠️"}
        print(f"{icons.get(type, '🔹')} [{type}] {message}")


class ParserEngine:
    def __init__(self, site_key):
        try:
            self.site_cfg = config.SITES[site_key]
            options = Options()
            options.add_experimental_option("debuggerAddress", f"127.0.0.1:{config.DEBUG_PORT}")
            self.driver = webdriver.Chrome(options=options)

            found = False
            for handle in self.driver.window_handles:
                self.driver.switch_to.window(handle)
                if self.site_cfg["domain"] in self.driver.current_url:
                    Logger.log(f"Подключился к вкладке: {self.driver.current_url}", "SUCCESS")
                    found = True
                    break
            if not found:
                Logger.log("Нужная вкладка не найдена! Открой Kwork в Chrome.", "WARN")
        except Exception as e:
            Logger.log(f"Ошибка инициализации: {e}", "ERROR")

    def press_show_more(self):
        """Парсит ВСЕ страницы через изменение URL (page=1, 2, 3...)"""
        Logger.log("Запуск глубокого сканирования всех страниц...", "INFO")
        all_links = []
        base_url = self.driver.current_url

        # Убираем старый параметр page, если он был
        base_url = re.sub(r'[&?]?page=\d+', '', base_url)
        connector = "&" if "?" in base_url else "?"

        page = 1
        while True:
            target_url = f"{base_url}{connector}page={page}"
            Logger.log(f"Сканирую страницу {page}: {target_url}")

            self.driver.get(target_url)
            time.sleep(2)  # Ждем прогрузки страницы

            html = self.driver.page_source
            page_links = list(set(re.findall(self.site_cfg["link_pattern"], html)))

            if not page_links or page > 20:  # Лимит 20 страниц, чтобы не уйти в бесконечность
                Logger.log(f"Загрузка завершена на странице {page}. Проектов больше нет.", "SUCCESS")
                break

            new_links = [l for l in page_links if l not in all_links]
            if not new_links:  # Если на новой странице только те ссылки, что мы уже видели
                break

            all_links.extend(new_links)
            page += 1

        self.found_links_pool = all_links
        # Возвращаемся на исходную
        self.driver.get(base_url)

    def extract_data(self):
        results = []
        try:
            # Если мы уже напылесосили ссылки в press_show_more, берем их
            links_to_scan = getattr(self, 'found_links_pool', [])

            # Если пула нет (например, запущен мониторинг), берем ссылки с текущей страницы
            if not links_to_scan:
                html = self.driver.page_source
                links_to_scan = list(set(re.findall(self.site_cfg["link_pattern"], html)))

            Logger.log(f"Найдено ссылок для анализа: {len(links_to_scan)}")

            search_url = self.driver.current_url

            for i, url in enumerate(links_to_scan, 1):
                try:
                    full_url = url if url.startswith('http') else self.site_cfg["domain"] + url
                    self.driver.get(full_url)
                    time.sleep(1.2)

                    # Заголовок
                    title = "Без названия"
                    for selector in self.site_cfg["inner_title"].split(','):
                        try:
                            el = self.driver.find_element(By.CSS_SELECTOR, selector.strip())
                            if el.text:
                                title = el.text.strip()
                                break
                        except:
                            continue

                    # Цена
                    price = "Уточнить цену"
                    body_text = self.driver.find_element(By.TAG_NAME, "body").text
                    matches = re.findall(self.site_cfg["price_pattern"], body_text)
                    if matches:
                        price = max(matches, key=len).replace('\u00a0', ' ').strip()

                    results.append({"title": title, "price": price, "url": full_url})
                    Logger.log(f"[{i}/{len(links_to_scan)}] Собрано: {price} | {title}")

                except:
                    continue

            # Очищаем пул после завершения
            self.found_links_pool = []
            self.driver.get(search_url)

        except Exception as e:
            Logger.log(f"Глобальный сбой: {e}", "ERROR")
        return results

    def send_tg(self, text):
        try:
            url = f"https://api.telegram.org/bot{config.TELEGRAM_TOKEN}/sendMessage"
            requests.post(url, data={"chat_id": config.CHAT_ID, "text": text, "parse_mode": "HTML"})
        except:
            pass