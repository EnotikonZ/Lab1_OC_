import os  # Модуль для работы с ОС (файлы, процессы и т.д.)
import platform  # Модуль для получения информации о платформе
import getpass  # Модуль для получения имени пользователя
import socket  # Модуль для работы с сетью и hostname
import sys  # Модуль для работы с системными параметрами
import stat  # Модуль для работы c типами файлов (почти не используется здесь)


def read_os_release():  # Функция для чтения /etc/os-release
    path = "/etc/os-release"  # Путь к файлу с информацией о дистрибутиве
    data = {}  # Словарь для хранения ключ=значение
    try:  # Пытаемся открыть файл
        with open(path, "r", encoding="utf-8") as f:  # Открываем файл в текстовом режиме
            for line in f:  # Читаем файл построчно
                line = line.strip()  # Убираем пробелы по краям
                if not line or "=" not in line:  # Пропускаем пустые строки и строки без "="
                    continue  # Переходим к следующей строке
                key, value = line.split("=", 1)  # Разделяем строку на ключ и значение
                value = value.strip().strip('"')  # Убираем пробелы и кавычки
                data[key] = value  # Сохраняем в словарь
    except FileNotFoundError:  # Если файл не найден
        return "Unknown Linux (no /etc/os-release)"  # Возвращаем строку по умолчанию

    if "PRETTY_NAME" in data:  # Если в файле есть PRETTY_NAME
        return data["PRETTY_NAME"]  # Возвращаем его значение
    name = data.get("NAME", "Linux")  # Иначе берём NAME (или Linux по умолчанию)
    version = data.get("VERSION", "")  # Версия дистрибутива
    return (name + " " + version).strip()  # Склеиваем и убираем пробелы по краям


def read_meminfo():  # Функция для чтения /proc/meminfo
    info = {}  # Словарь для хранения полей памяти
    try:  # Пытаемся открыть файл
        with open("/proc/meminfo", "r", encoding="utf-8") as f:  # Файл с информацией о памяти
            for line in f:  # Читаем построчно
                parts = line.split(":")  # Разделяем на ключ и значение
                if len(parts) != 2:  # Если формат не как "ключ: значение"
                    continue  # Пропускаем строку
                key = parts[0].strip()  # Имя поля (например, MemTotal)
                val = parts[1].strip()  # Значение (например, "16343440 kB")
                val_parts = val.split()  # Разбиваем значение по пробелам
                if not val_parts:  # Если нет числа
                    continue  # Пропускаем
                try:  # Пытаемся преобразовать первое значение в число
                    num = int(val_parts[0])  # Число в килобайтах
                except ValueError:  # Если не получилось
                    continue  # Пропускаем
                info[key] = num  # Сохраняем число в словарь
    except FileNotFoundError:  # Если /proc/meminfo не найден
        pass  # Просто игнорируем
    return info  # Возвращаем словарь с памятью


def get_memory_info():  # Функция, которая превращает meminfo в удобный вид
    meminfo = read_meminfo()  # Читаем /proc/meminfo
    kb_to_mb = 1024  # Количество килобайт в мегабайте (1024)

    total_kb = meminfo.get("MemTotal", 0)  # Всего RAM (kB)
    free_kb = meminfo.get("MemAvailable", meminfo.get("MemFree", 0))  # Доступная RAM (предпочитаем MemAvailable)

    swap_total_kb = meminfo.get("SwapTotal", 0)  # Всего swap (kB)
    swap_free_kb = meminfo.get("SwapFree", 0)  # Свободный swap (kB)

    vmalloc_total_kb = meminfo.get("VmallocTotal", 0)  # Всего виртуальной памяти (если есть)

    return {  # Возвращаем словарь с памятью в МБ
        "ram_total_mb": total_kb // kb_to_mb,  # Всего RAM в МБ
        "ram_free_mb": free_kb // kb_to_mb,  # Свободная RAM в МБ
        "swap_total_mb": swap_total_kb // kb_to_mb,  # Всего swap в МБ
        "swap_free_mb": swap_free_kb // kb_to_mb,  # Свободный swap в МБ
        "vmalloc_total_mb": vmalloc_total_kb // kb_to_mb if vmalloc_total_kb else None,  # Виртуальная память (если есть)
    }


def get_load_average():  # Функция для получения средней нагрузки системы
    try:  # Пытаемся прочитать /proc/loadavg
        with open("/proc/loadavg", "r", encoding="utf-8") as f:  # Открываем файл
            data = f.read().strip().split()  # Читаем строку и разбиваем по пробелам
            if len(data) >= 3:  # Первые три числа — нагрузки за 1/5/15 минут
                return float(data[0]), float(data[1]), float(data[2])  # Возвращаем три float
    except FileNotFoundError:  # Если нет файла
        pass  # Игнорируем

    if hasattr(os, "getloadavg"):  # Если у os есть getloadavg
        return os.getloadavg()  # Используем его
    return None, None, None  # Иначе возвращаем None'ы


def parse_mounts():  # Функция для чтения списка точек монтирования
    mounts = []  # Список для монтированных файловых систем
    try:  # Пытаемся открыть /proc/mounts
        with open("/proc/mounts", "r", encoding="utf-8") as f:  # Открываем файл
            for line in f:  # Читаем построчно
                parts = line.split()  # Разбиваем строку по пробелам
                if len(parts) < 3:  # Нужно минимум три поля: device, mountpoint, fstype
                    continue  # Пропускаем некорректные строки
                device, mnt, fstype = parts[0], parts[1], parts[2]  # Распаковываем поля
                mounts.append((device, mnt, fstype))  # Добавляем кортеж в список
    except FileNotFoundError:  # Если /proc/mounts нет
        pass  # Игнорируем
    return mounts  # Возвращаем список монтирований


def is_virtual_fs(fstype):  # Функция, чтобы определить "виртуальную" ФС
    virtual_fs = {  # Множество типов псевдо-файловых систем
        "proc",
        "sysfs",
        "tmpfs",
        "devtmpfs",
        "devpts",
        "cgroup",
        "cgroup2",
        "overlay",
        "squashfs",
        "rpc_pipefs",
        "nsfs",
        "autofs",
        "debugfs",
        "mqueue",
        "hugetlbfs",
        "configfs",
        "fusectl",
        "binfmt_misc",
        "pstore",
        "securityfs",
        "ramfs",
        "efivarfs",
    }
    return fstype in virtual_fs  # Возвращаем True, если тип файловой системы виртуальный


def get_drives_info():  # Функция для получения информации о логических дисках
    mounts = parse_mounts()  # Получаем список монтирований
    seen = set()  # Множество для отслеживания уже обработанных пар (device, mount)
    drives = []  # Список для результата

    for device, mnt, fstype in mounts:  # Перебираем все точки монтирования
        key = (device, mnt)  # Формируем ключ (для устранения дубликатов)
        if key in seen:  # Если уже видели такой ключ
            continue  # Пропускаем
        seen.add(key)  # Добавляем в множество

        if is_virtual_fs(fstype):  # Если файловая система виртуальная
            continue  # Пропускаем её

        try:  # Пытаемся получить статистику через statvfs
            st = os.statvfs(mnt)  # Получаем структуру statvfs для точки монтирования
        except OSError:  # Если ошибка доступа
            continue  # Пропускаем

        total_bytes = st.f_blocks * st.f_frsize  # Общее количество байтов на диске
        free_bytes = st.f_bavail * st.f_frsize  # Доступное пользователю свободное место

        gb = 1024 * 1024 * 1024  # Байт в гигабайте
        total_gb = total_bytes / gb if total_bytes > 0 else 0  # Переводим общий объём в ГБ
        free_gb = free_bytes / gb if free_bytes > 0 else 0  # Переводим свободный объём в ГБ

        drives.append(  # Добавляем словарь с информацией о диске
            {
                "mount": mnt,  # Точка монтирования
                "fs": fstype,  # Тип файловой системы
                "device": device,  # Устройство (например, /dev/sda1)
                "free_gb": free_gb,  # Свободное место в ГБ
                "total_gb": total_gb,  # Общий размер в ГБ
            }
        )

    return drives  # Возвращаем список дисков


def main():  # Главная функция
    if sys.platform.startswith("linux") is False:  # Проверяем, что мы на Linux
        print("Эта программа предназначена для запуска под Linux.")  # Сообщаем о неправильной платформе
        sys.exit(1)  # Завершаем выполнение с кодом 1

    distro = read_os_release()  # Читаем информацию о дистрибутиве из /etc/os-release
    uname = platform.uname()  # Получаем структуру uname с информацией о системе
    kernel = f"{uname.system} {uname.release}"  # Формируем строку о ядре (например, Linux 5.15.0)
    arch = uname.machine  # Получаем архитектуру процессора (например, x86_64)

    try:  # Пытаемся получить имя текущего пользователя
        user = getpass.getuser()  # Имя пользователя
    except Exception:  # Если что-то пошло не так
        user = "Unknown"  # Ставим Unknown
    hostname = socket.gethostname()  # Получаем имя хоста

    mem = get_memory_info()  # Получаем информацию о памяти

    procs = os.cpu_count() or 0  # Получаем количество логических процессоров (если None — делаем 0)

    load1, load5, load15 = get_load_average()  # Получаем среднюю нагрузку за 1, 5 и 15 минут

    drives = get_drives_info()  # Получаем список дисков

    print(f"OS: {distro}")  # Печатаем ОС
    print(f"Kernel: {kernel}")  # Печатаем ядро
    print(f"Architecture: {arch}")  # Печатаем архитектуру
    print(f"Hostname: {hostname}")  # Печатаем hostname
    print(f"User: {user}")  # Печатаем имя пользователя
    print(f"RAM: {mem['ram_free_mb']}MB free / {mem['ram_total_mb']}MB total")  # Печатаем состояние RAM
    print(  # Печатаем состояние swap
        f"Swap: {mem['swap_total_mb']}MB total / {mem['swap_free_mb']}MB free"
    )
    if mem["vmalloc_total_mb"] is not None:  # Если есть информация о VmallocTotal
        print(f"Virtual memory: {mem['vmalloc_total_mb']} MB")  # Печатаем виртуальную память
    else:
        print("Virtual memory: N/A (VmallocTotal not available)")  # Сообщаем, что не удалось прочитать

    print(f"Processors: {procs}")  # Печатаем количество процессоров
    if all(v is not None for v in (load1, load5, load15)):  # Если все три значения нагрузки есть
        print(f"Load average: {load1:.2f}, {load5:.2f}, {load15:.2f}")  # Печатаем нагрузку
    else:
        print("Load average: N/A")  # Иначе — информация недоступна

    print("Drives:")  # Заголовок списка дисков
    for d in drives:  # Перебираем все диски
        print(  # Печатаем информацию о каждой точке монтирования
            f"  {d['mount']:<10} {d['fs']:<8} "
            f"{d['free_gb']:.0f}GB free / {d['total_gb']:.0f}GB total"
        )


if __name__ == "__main__":  # Если скрипт запущен напрямую
    main()  # Выполняем main()
