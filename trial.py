import os.path
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import docx
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

def fill_modal_field(driver, field_locator, value, by=By.ID):
    """Улучшенная функция заполнения полей в модальном окне"""
    attempts = 3
    while attempts > 0:
        try:
            field = WebDriverWait(driver, 10).until(
                EC.visibility_of_element_located((by, field_locator)))
            field.click()
            time.sleep(0.3)
            field.clear()
            field.send_keys(value)
            print(f"✔ Поле {field_locator} заполнено: '{value}'")
            return True
        except Exception as e:
            print(f"⚠ Попытка {4 - attempts}: Не удалось заполнить поле {field_locator}. Ошибка: {str(e)}")
            attempts -= 1
            time.sleep(1)
    return False

def read_docx_file(filename):
    """Чтение данных из .docx файла"""
    try:
        doc = docx.Document(filename)
        print(list([p.text for p in doc.paragraphs if p.text.strip()]))
        return list([p.text for p in doc.paragraphs if p.text.strip()])
    except Exception as e:
        print(f"Ошибка чтения файла: {e}")
        return None

# Функция для безопасного заполнения поля
def fill_field(field_num, value):
    attempts = 3
    while attempts > 0:
        try:
            # Ищем поле по XPath с учетом структуры Google Forms
            field = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, f"(//div[@role='listitem']//input[@type='text'] | //div[@role='listitem']//textarea)[{field_num}]")))
            field.click()
            time.sleep(0.5)
            field.clear()
            field.send_keys(value)
            print(f"✔ Поле {field_num} заполнено: '{value}'")
            return True
        except Exception as e:
            print(f"⚠ Попытка {4 - attempts}: Не удалось заполнить поле {field_num}")
            attempts -= 1
            time.sleep(1)
            return False
    return None

# Конфигурация
url = "http://portal.tower2000.ru/"
input_file = r"C:\Users\secretary\Desktop\паркинг.docx"

# Проверка файла
if not os.path.exists(input_file):
    print(f"Файл {input_file} не найден!")
    exit()

# Чтение данных
input_data = read_docx_file(input_file)
if not input_data:
    exit()

for iter in range(len(input_data) - 1):
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-infobars")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    # Сохраняем cookies между сессиями
    chrome_options.add_argument(
        f"user-data-dir=C:\\Users\\secretary\\AppData\\Local\\Google\\Chrome\\User Data\\SeleniumProfile")

    service = Service()
    driver = webdriver.Chrome(service=service, options=chrome_options)
    try:
        driver.get(url)

        # Ожидание входа (проверка по элементу после входа)
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located(
                (By.XPATH, "//*[contains(text(), 'Меню') or contains(text(), 'Гранд Кастель')]"))
        )


        # Попробуем несколько вариантов клика
        try:
            # Вариант 1 - обычный клик
            invite_button = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable((By.XPATH, "//div[@role='button' and contains(., 'Новое пригашение')]")))
            invite_button.click()
        except:
            # Вариант 2 - клик через JavaScript
            try:
                button = WebDriverWait(driver, 15).until(
                    EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Новое пригашение')]")))
                driver.execute_script("arguments[0].click();", button)
            except Exception as e:
                print(f"Не удалось нажать кнопку: {str(e)}")
                # Сохраняем скриншот для диагностики
                driver.save_screenshot('button_error.png')
                raise

        WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located((By.CLASS_NAME, "modal-content"))
        )

        try:
            # Ожидание появления модального окна
            WebDriverWait(driver, 15).until(
                EC.visibility_of_element_located((By.CLASS_NAME, "modal-content"))
            )

            # Заполнение полей с правильными локаторами
            fill_modal_field(driver, "name", 'ООО "Гранд Кастель"')  # Наименование
            fill_modal_field(driver, "gosnomer", input_data[iter].split()[0])  # Гос. номер
            fill_modal_field(driver, "date", "17072025")  # Дата
            time.sleep(0.5)
            # Поле марки (по name, а не по ID)
            fill_modal_field(driver, "model", input_data[iter].split()[1], by=By.NAME)
            time.sleep(0.5)

            # Выбор зоны (если нужно)
            zone_select = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.ID, "zone"))
            )
            zone_select.click()
            WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//option[contains(text(), 'Р1')]"))
            ).click()

            # Нажатие кнопки "Далее"
            next_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.ID, "generate"))
            )
            next_button.click()

            # Ожидание второго шага формы
            WebDriverWait(driver, 10).until(
                EC.visibility_of_element_located((By.XPATH, "//h2[contains(text(), 'Проверка данных')]"))
            )

            # Подтверждение отправки
            submit_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//input[@type='submit']"))
            )
            submit_button.click()

            # Ожидание закрытия модального окна
            WebDriverWait(driver, 10).until(
                EC.invisibility_of_element_located((By.CLASS_NAME, "modal-content"))
            )
            print("✅ Форма успешно отправлена")

        except Exception as e:
            print(f"Ошибка при работе с модальным окном: {str(e)}")
        print("Данные успешно введены!")
        time.sleep(2)

    except Exception as e:
        print(f"Ошибка: {str(e)}")
    finally:
        driver.quit()

# Настройка Selenium (исправленная часть)
service = Service()  # Создаем объект Service
driver = webdriver.Chrome(service=service)  # Передаем service вместо executable_path
try:
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-infobars")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    # Сохраняем кукис между сессиями
    chrome_options.add_argument(
        f"user-data-dir=C:\\Users\\secretary\\AppData\\Local\\Google\\Chrome\\User Data\\SeleniumProfile")

    service = Service()
    driver = webdriver.Chrome(service=service, options=chrome_options)
    try:
        driver.get(url)

        # Ожидание входа (проверка по элементу после входа)
        WebDriverWait(driver, 3).until(
            EC.presence_of_element_located(
                (By.XPATH, "//*[contains(text(), 'Меню') or contains(text(), 'Гранд Кастель')]"))
        )

        # Попробуем несколько вариантов клика
        try:
            # Вариант 1 - обычный клик
            invite_button = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable((By.XPATH, "//div[@role='button' and contains(., 'Новое пригашение')]")))
            invite_button.click()
        except:
            # Вариант 2 - клик через JavaScript
            try:
                button = WebDriverWait(driver, 15).until(
                    EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Новое пригашение')]")))
                driver.execute_script("arguments[0].click();", button)
            except Exception as e:
                print(f"Не удалось нажать кнопку: {str(e)}")
                raise

        WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located((By.CLASS_NAME, "modal-content"))
        )

        try:
            # Ожидание появления модального окна
            WebDriverWait(driver, 15).until(
                EC.visibility_of_element_located((By.CLASS_NAME, "modal-content"))
            )

            # Заполнение полей с правильными локаторами
            fill_modal_field(driver, "name", 'ООО "Гранд Кастель"')  # Наименование
            fill_modal_field(driver, "gosnomer", input_data[len(input_data)-1].split()[len(input_data[len(input_data)].split()) - 1])  # Гос. номер
            fill_modal_field(driver, "date", "17072025")  # Дата
            time.sleep(0.5)
            # Поле марки (по name, а не по ID)
            fill_modal_field(driver, "model", input_data[len(input_data)-1].split()[len(input_data[len(input_data)].split()) - 2], by=By.NAME)
            time.sleep(0.5)

            # Выбор зоны (если нужно)
            zone_select = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.ID, "zone"))
            )
            zone_select.click()
            WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//option[contains(text(), 'Р1')]"))
            ).click()

            # Нажатие кнопки "Далее"
            next_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.ID, "generate"))
            )
            next_button.click()

            # Ожидание второго шага формы
            WebDriverWait(driver, 10).until(
                EC.visibility_of_element_located((By.XPATH, "//h2[contains(text(), 'Проверка данных')]"))
            )

            # Подтверждение отправки
            submit_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//input[@type='submit']"))
            )
            #submit_button.click()

            # Ожидание закрытия модального окна
            WebDriverWait(driver, 10).until(
                EC.invisibility_of_element_located((By.CLASS_NAME, "modal-content"))
            )
            print("✅ Форма успешно отправлена")

        except Exception as e:
            print(f"Ошибка при работе с модальным окном: {str(e)}")
        print("Данные успешно введены!")
        time.sleep(2)

    except Exception as e:
        print(f"Ошибка: {str(e)}")
    finally:
        driver.quit()

except Exception as e:
    print(f"Ошибка: {str(e)}")
finally:
    driver.quit()