import ctypes  # Модуль для работы с C-библиотеками (WinAPI)
from ctypes import wintypes  # Упрощённый доступ к типам Windows
import sys  # Модуль для доступа к системным параметрам и платформе


class MEMORYSTATUSEX(ctypes.Structure):  # Описание структуры MEMORYSTATUSEX для GlobalMemoryStatusEx
    _fields_ = [  # Поля структуры
        ("dwLength", wintypes.DWORD),  # Размер структуры
        ("dwMemoryLoad", wintypes.DWORD),  # Загруженность памяти в процентах
        ("ullTotalPhys", ctypes.c_ulonglong),  # Всего физической памяти (байт)
        ("ullAvailPhys", ctypes.c_ulonglong),  # Доступно физической памяти (байт)
        ("ullTotalPageFile", ctypes.c_ulonglong),  # Всего файла подкачки (байт)
        ("ullAvailPageFile", ctypes.c_ulonglong),  # Доступно файла подкачки (байт)
        ("ullTotalVirtual", ctypes.c_ulonglong),  # Всего виртуальной памяти (байт)
        ("ullAvailVirtual", ctypes.c_ulonglong),  # Доступно виртуальной памяти (байт)
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),  # Зарезервировано, обычно 0
    ]

    def __init__(self, *args, **kwargs):  # Конструктор класса
        super().__init__(*args, **kwargs)  # Вызов конструктора базового класса
        self.dwLength = ctypes.sizeof(self)  # Записываем в dwLength размер структуры


class PERFORMANCE_INFORMATION(ctypes.Structure):  # Структура для GetPerformanceInfo
    _fields_ = [  # Поля структуры
        ("cb", wintypes.DWORD),  # Размер структуры
        ("CommitTotal", ctypes.c_size_t),  # Используемый коммит (страницы в памяти + подкачке)
        ("CommitLimit", ctypes.c_size_t),  # Лимит коммита (RAM + файл подкачки)
        ("CommitPeak", ctypes.c_size_t),  # Пиковый коммит
        ("PhysicalTotal", ctypes.c_size_t),  # Всего физической памяти (в страницах)
        ("PhysicalAvailable", ctypes.c_size_t),  # Доступно физической памяти (в страницах)
        ("SystemCache", ctypes.c_size_t),  # Страницы, используемые системным кэшем
        ("KernelTotal", ctypes.c_size_t),  # Страницы ядра
        ("KernelPaged", ctypes.c_size_t),  # Страницы ядра в pageable-памяти
        ("KernelNonpaged", ctypes.c_size_t),  # Страницы ядра в nonpaged-памяти
        ("PageSize", ctypes.c_size_t),  # Размер страницы (байты)
        ("HandleCount", wintypes.DWORD),  # Количество дескрипторов
        ("ProcessCount", wintypes.DWORD),  # Количество процессов
        ("ThreadCount", wintypes.DWORD),  # Количество потоков
    ]

    def __init__(self, *args, **kwargs):  # Конструктор структуры
        super().__init__(*args, **kwargs)  # Вызов базового конструктора
        self.cb = ctypes.sizeof(self)  # Заполняем поле cb размером структуры


class SYSTEM_INFO_UNION(ctypes.Union):  # Объединение, часть SYSTEM_INFO
    _fields_ = [
        ("dwOemId", wintypes.DWORD),  # Старое поле OEM ID
        ("w", wintypes.WORD * 2),  # Массив из двух WORD (используем для архитектуры)
    ]


class SYSTEM_INFO(ctypes.Structure):  # Структура для GetNativeSystemInfo
    _fields_ = [
        ("u", SYSTEM_INFO_UNION),  # Объединение с архитектурой
        ("dwPageSize", wintypes.DWORD),  # Размер страницы
        ("lpMinimumApplicationAddress", wintypes.LPVOID),  # Минимальный адрес для приложений
        ("lpMaximumApplicationAddress", wintypes.LPVOID),  # Максимальный адрес для приложений
        ("dwActiveProcessorMask", ctypes.c_size_t),  # Маска активных процессоров
        ("dwNumberOfProcessors", wintypes.DWORD),  # Количество логических процессоров
        ("dwProcessorType", wintypes.DWORD),  # Тип процессора (устаревшее)
        ("dwAllocationGranularity", wintypes.DWORD),  # Гранулярность распределения
        ("wProcessorLevel", wintypes.WORD),  # Уровень процессора
        ("wProcessorRevision", wintypes.WORD),  # Ревизия процессора
    ]


class RTL_OSVERSIONINFOW(ctypes.Structure):  # Структура для RtlGetVersion
    _fields_ = [
        ("dwOSVersionInfoSize", wintypes.DWORD),  # Размер структуры
        ("dwMajorVersion", wintypes.DWORD),  # Мажорная версия ОС
        ("dwMinorVersion", wintypes.DWORD),  # Минорная версия ОС
        ("dwBuildNumber", wintypes.DWORD),  # Номер сборки
        ("dwPlatformId", wintypes.DWORD),  # Платформа
        ("szCSDVersion", wintypes.WCHAR * 128),  # Строка с дополнительной информацией (Service Pack и т.п.)
    ]

    def __init__(self, *args, **kwargs):  # Конструктор
        super().__init__(*args, **kwargs)  # Вызов базового конструктора
        self.dwOSVersionInfoSize = ctypes.sizeof(self)  # Заполняем размер структуры


# Константы архитектуры процессора для поля wProcessorArchitecture
PROCESSOR_ARCHITECTURE_INTEL = 0  # x86
PROCESSOR_ARCHITECTURE_ARM = 5  # ARM 32-bit
PROCESSOR_ARCHITECTURE_IA64 = 6  # Itanium
PROCESSOR_ARCHITECTURE_AMD64 = 9  # x64
PROCESSOR_ARCHITECTURE_ARM64 = 12  # ARM64


def get_last_error_message():  # Функция для получения текста последней ошибки WinAPI
    error_code = ctypes.GetLastError()  # Получаем код последней ошибки
    if not error_code:  # Если ошибки нет (код 0)
        return "No error"  # Возвращаем строку "нет ошибки"
    buf = ctypes.create_unicode_buffer(512)  # Выделяем буфер для сообщения
    kernel32 = ctypes.windll.kernel32  # Загружаем библиотеку kernel32
    kernel32.FormatMessageW(  # Вызываем FormatMessage для получения текста ошибки
        0x00001000,  # FORMAT_MESSAGE_FROM_SYSTEM — брать текст из системы
        None,  # Нет пользовательского источника
        error_code,  # Код ошибки
        0,  # Язык по умолчанию
        buf,  # Буфер для строки
        len(buf),  # Размер буфера
        None,  # Дополнительные аргументы не используются
    )
    return f"Error {error_code}: {buf.value.strip()}"  # Возвращаем собранную строку


def get_os_version():  # Функция для получения версии Windows через RtlGetVersion
    try:  # Оборачиваем в try для перехвата исключений
        ntdll = ctypes.WinDLL("ntdll")  # Загружаем библиотеку ntdll
        RtlGetVersion = ntdll.RtlGetVersion  # Получаем функцию RtlGetVersion
        RtlGetVersion.argtypes = [ctypes.POINTER(RTL_OSVERSIONINFOW)]  # Описываем типы аргументов
        RtlGetVersion.restype = wintypes.DWORD  # Описываем возвращаемый тип

        info = RTL_OSVERSIONINFOW()  # Создаем экземпляр структуры
        status = RtlGetVersion(ctypes.byref(info))  # Вызываем функцию, передавая указатель на структуру
        if status != 0:  # Если возвращен не ноль — ошибка
            raise OSError(f"RtlGetVersion failed: status={status}")  # Генерируем исключение

        major = info.dwMajorVersion  # Мажорная версия
        minor = info.dwMinorVersion  # Минорная версия
        build = info.dwBuildNumber  # Номер сборки

        if major >= 10:  # Если версия 10 или выше
            name = "Windows 10 or Greater"  # Считаем, что это Windows 10 или новее
        elif major == 6 and minor == 3:  # Проверяем 6.3
            name = "Windows 8.1"  # Windows 8.1
        elif major == 6 and minor == 2:  # Проверяем 6.2
            name = "Windows 8"  # Windows 8
        elif major == 6 and minor == 1:  # Проверяем 6.1
            name = "Windows 7"  # Windows 7
        else:  # Все остальные случаи
            name = f"Windows {major}.{minor}"  # Общее название

        return f"{name} (build {build})"  # Возвращаем строку с именем и build
    except Exception as e:  # Ловим любые исключения
        return f"Unknown Windows version ({e})"  # Возвращаем строку об ошибке


def get_memory_info():  # Функция для получения информации о памяти
    kernel32 = ctypes.windll.kernel32  # Загружаем kernel32
    mem_status = MEMORYSTATUSEX()  # Создаем структуру состояния памяти
    res = kernel32.GlobalMemoryStatusEx(ctypes.byref(mem_status))  # Вызываем GlobalMemoryStatusEx
    if not res:  # Если вернулся 0 — ошибка
        raise OSError(f"GlobalMemoryStatusEx failed: {get_last_error_message()}")  # Бросаем исключение

    total_phys = mem_status.ullTotalPhys  # Всего физической памяти
    avail_phys = mem_status.ullAvailPhys  # Доступно физической памяти
    used_phys = total_phys - avail_phys  # Используется физической памяти

    total_virt = mem_status.ullTotalVirtual  # Всего виртуальной памяти
    avail_virt = mem_status.ullAvailVirtual  # Доступно виртуальной памяти
    used_virt = total_virt - avail_virt  # Используется виртуальной памяти

    load = mem_status.dwMemoryLoad  # Загруженность памяти в процентах

    mb = 1024 * 1024  # Количество байт в мегабайте
    return {  # Возвращаем словарь с данными
        "ram_used_mb": used_phys // mb,  # Используемая RAM в МБ
        "ram_total_mb": total_phys // mb,  # Всего RAM в МБ
        "virt_used_mb": used_virt // mb,  # Используемая виртуальная память в МБ
        "virt_total_mb": total_virt // mb,  # Всего виртуальной памяти в МБ
        "memory_load": load,  # Загрузка памяти в процентах
    }


def get_pagefile_info():  # Функция для получения информации о файле подкачки
    psapi = ctypes.WinDLL("psapi")  # Загружаем библиотеку psapi
    GetPerformanceInfo = psapi.GetPerformanceInfo  # Получаем функцию GetPerformanceInfo
    GetPerformanceInfo.argtypes = [ctypes.POINTER(PERFORMANCE_INFORMATION), wintypes.DWORD]  # Описываем аргументы
    GetPerformanceInfo.restype = wintypes.BOOL  # Описываем возвращаемый тип

    perf = PERFORMANCE_INFORMATION()  # Создаём структуру с информацией
    if not GetPerformanceInfo(ctypes.byref(perf), perf.cb):  # Вызываем функцию
        raise OSError(f"GetPerformanceInfo failed: {get_last_error_message()}")  # Ошибка, если вернулось False

    page_size = perf.PageSize  # Получаем размер страницы

    pagefile_total_bytes = max(0, (perf.CommitLimit - perf.PhysicalTotal)) * page_size  # Оценка общего размера файла подкачки
    pagefile_used_bytes = max(0, (perf.CommitTotal - perf.PhysicalAvailable)) * page_size  # Оценка используемого файла подкачки

    mb = 1024 * 1024  # Байтов в мегабайте
    return {  # Возвращаем словарь
        "pagefile_used_mb": pagefile_used_bytes // mb,  # Используемый файл подкачки в МБ
        "pagefile_total_mb": pagefile_total_bytes // mb,  # Общий размер файла подкачки в МБ
    }


def get_system_info():  # Функция для получения информации о системе
    kernel32 = ctypes.windll.kernel32  # Загружаем kernel32
    GetNativeSystemInfo = kernel32.GetNativeSystemInfo  # Получаем функцию GetNativeSystemInfo
    GetNativeSystemInfo.argtypes = [ctypes.POINTER(SYSTEM_INFO)]  # Описываем её аргументы

    info = SYSTEM_INFO()  # Создаем структуру SYSTEM_INFO
    GetNativeSystemInfo(ctypes.byref(info))  # Вызываем функцию и заполняем структуру

    arch = info.u.w[0]  # Получаем архитектуру процессора (wProcessorArchitecture)

    if arch == PROCESSOR_ARCHITECTURE_AMD64:  # Если архитектура x64
        arch_str = "x64 (AMD64)"  # Строка для x64
    elif arch == PROCESSOR_ARCHITECTURE_INTEL:  # Если x86
        arch_str = "x86"  # Строка для x86
    elif arch == PROCESSOR_ARCHITECTURE_ARM:  # Если ARM
        arch_str = "ARM"  # Строка для ARM
    elif arch == PROCESSOR_ARCHITECTURE_ARM64:  # Если ARM64
        arch_str = "ARM64"  # Строка для ARM64
    elif arch == PROCESSOR_ARCHITECTURE_IA64:  # Если Itanium
        arch_str = "IA64"  # Строка для IA64
    else:  # Неизвестная архитектура
        arch_str = f"Unknown ({arch})"  # Пишем Unknown

    return {  # Возвращаем словарь
        "architecture": arch_str,  # Строка с архитектурой
        "processors": info.dwNumberOfProcessors,  # Количество логических процессоров
    }


def get_computer_and_user_name():  # Функция для получения имени компьютера и пользователя
    kernel32 = ctypes.windll.kernel32  # Загружаем kernel32
    advapi32 = ctypes.windll.advapi32  # Загружаем advapi32

    ComputerNamePhysicalDnsHostname = 5  # Константа для GetComputerNameExW (физическое DNS-имя)
    size = wintypes.DWORD(0)  # Переменная для длины строки

    kernel32.GetComputerNameExW(ComputerNamePhysicalDnsHostname, None, ctypes.byref(size))  # Первый вызов для получения размера
    buf = ctypes.create_unicode_buffer(size.value + 1)  # Выделяем буфер нужного размера
    if not kernel32.GetComputerNameExW(ComputerNamePhysicalDnsHostname, buf, ctypes.byref(size)):  # Второй вызов для получения имени
        comp_name = f"Unknown ({get_last_error_message()})"  # В случае ошибки — Unknown
    else:
        comp_name = buf.value  # Иначе берём строку из буфера

    UNLEN = 256  # Максимальная длина имени пользователя
    user_buf = ctypes.create_unicode_buffer(UNLEN + 1)  # Буфер для имени пользователя
    user_size = wintypes.DWORD(UNLEN + 1)  # Переменная для длины
    if not advapi32.GetUserNameW(user_buf, ctypes.byref(user_size)):  # Вызываем GetUserNameW
        user_name = f"Unknown ({get_last_error_message()})"  # В случае ошибки
    else:
        user_name = user_buf.value  # Иначе имя пользователя

    return comp_name, user_name  # Возвращаем имя компьютера и пользователя


def get_drives_info():  # Функция для получения информации о логических дисках
    kernel32 = ctypes.windll.kernel32  # Загружаем kernel32

    length = kernel32.GetLogicalDriveStringsW(0, None)  # Первый вызов для получения длины строки с дисками
    if length == 0:  # Если вернулся 0 — ошибка
        raise OSError(f"GetLogicalDriveStringsW (size) failed: {get_last_error_message()}")  # Бросаем исключение

    buf = ctypes.create_unicode_buffer(length + 1)  # Создаём буфер нужного размера
    if kernel32.GetLogicalDriveStringsW(length, buf) == 0:  # Второй вызов для получения списка дисков
        raise OSError(f"GetLogicalDriveStringsW failed: {get_last_error_message()}")  # Ошибка при запросе

    drives = [d for d in buf.value.split("\x00") if d]  # Разделяем строку по нулевым символам и удаляем пустые

    res = []  # Список для результата
    for d in drives:  # Перебираем все диски
        free_bytes_avail = ctypes.c_ulonglong(0)  # Доступные пользователю байты
        total_bytes = ctypes.c_ulonglong(0)  # Всего байтов
        total_free_bytes = ctypes.c_ulonglong(0)  # Всего свободных байтов

        if not kernel32.GetDiskFreeSpaceExW(  # Вызываем GetDiskFreeSpaceExW для получения размеров
            d,
            ctypes.byref(free_bytes_avail),
            ctypes.byref(total_bytes),
            ctypes.byref(total_free_bytes),
        ):
            res.append(  # В случае ошибки добавляем запись с текстом ошибки
                {
                    "drive": d,  # Буква диска
                    "error": get_last_error_message(),  # Сообщение об ошибке
                }
            )
            continue  # Переходим к следующему диску

        fs_name_buf = ctypes.create_unicode_buffer(255)  # Буфер для имени файловой системы
        vol_name_buf = ctypes.create_unicode_buffer(255)  # Буфер для имени тома
        serial_num = wintypes.DWORD()  # Серийный номер тома
        max_comp_len = wintypes.DWORD()  # Максимальная длина компонента имени файла
        fs_flags = wintypes.DWORD()  # Флаги файловой системы

        if ctypes.windll.kernel32.GetVolumeInformationW(  # Получаем информацию о томе
            d,
            vol_name_buf,
            len(vol_name_buf),
            ctypes.byref(serial_num),
            ctypes.byref(max_comp_len),
            ctypes.byref(fs_flags),
            fs_name_buf,
            len(fs_name_buf),
        ):
            fs_name = fs_name_buf.value  # Запоминаем имя файловой системы
        else:
            fs_name = "UnknownFS"  # Если ошибка — UnknownFS

        gb = 1024 * 1024 * 1024  # Байт в гигабайте
        res.append(  # Добавляем информацию о диске в список
            {
                "drive": d,  # Буква диска
                "fs": fs_name,  # Тип файловой системы
                "free_gb": total_free_bytes.value / gb,  # Свободное место в ГБ
                "total_gb": total_bytes.value / gb,  # Объём диска в ГБ
            }
        )

    return res  # Возвращаем список дисков


def main():  # Главная функция
    if sys.platform != "win32":  # Проверяем, что программа запущена под Windows
        print("Эта программа предназначена для запуска под Windows (win32).")  # Сообщение пользователю
        sys.exit(1)  # Выходим с кодом 1

    try:  # Пытаемся собрать всю информацию
        os_version = get_os_version()  # Получаем версию ОС
        mem = get_memory_info()  # Получаем информацию о памяти
        pagefile = get_pagefile_info()  # Получаем информацию о файле подкачки
        sysinfo = get_system_info()  # Получаем архитектуру и число процессоров
        comp_name, user_name = get_computer_and_user_name()  # Получаем имя компьютера и пользователя
        drives = get_drives_info()  # Получаем список дисков
    except Exception as e:  # Ловим любые ошибки
        print(f"Критическая ошибка: {e}")  # Печатаем сообщение
        sys.exit(1)  # Завершаем программу

    print(f"OS: {os_version}")  # Печатаем версию ОС
    print(f"Computer Name: {comp_name}")  # Печатаем имя компьютера
    print(f"User: {user_name}")  # Печатаем имя пользователя
    print(f"Architecture: {sysinfo['architecture']}")  # Печатаем архитектуру
    print(  # Печатаем использование RAM
        f"RAM: {mem['ram_used_mb']}MB / {mem['ram_total_mb']}MB"
    )
    print(  # Печатаем общий объём виртуальной памяти
        f"Virtual Memory: {mem['virt_total_mb']}MB"
    )
    print(f"Memory Load: {mem['memory_load']}%")  # Печатаем загрузку памяти
    print(  # Печатаем информацию о файле подкачки
        f"Pagefile: {pagefile['pagefile_used_mb']}MB / {pagefile['pagefile_total_mb']}MB"
    )
    print(f"Processors: {sysinfo['processors']}")  # Печатаем количество процессоров
    print("Drives:")  # Заголовок для списка дисков
    for d in drives:  # Перебираем все диски
        if "error" in d:  # Если была ошибка при чтении диска
            print(f"  - {d['drive']} (error: {d['error']})")  # Печатаем диск и ошибку
        else:  # Если всё хорошо
            print(  # Печатаем диск, файловую систему и объёмы
                f"  - {d['drive']} ({d['fs']}): "
                f"{d['free_gb']:.0f} GB free / {d['total_gb']:.0f} GB total"
            )


if __name__ == "__main__":  # Проверяем, что файл запущен как скрипт
    main()  # Вызываем main()
