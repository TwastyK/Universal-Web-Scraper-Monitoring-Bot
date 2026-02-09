import os
import config


class DBService:
    @staticmethod
    def is_new(url):
        try:
            if not os.path.exists(config.DB_FILE):
                with open(config.DB_FILE, "w", encoding="utf-8") as f:
                    pass

            with open(config.DB_FILE, "r", encoding="utf-8") as f:
                seen = f.read().splitlines()

            if url in seen:
                return False

            with open(config.DB_FILE, "a", encoding="utf-8") as f:
                f.write(url + "\n")
            return True
        except Exception as e:
            print(f"🚨 [DB ERROR]: Не удалось поработать с базой: {e}")
            return False