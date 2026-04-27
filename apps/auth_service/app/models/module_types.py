"""Available module types for the WarmHouse platform."""

MODULE_TYPES: dict[str, dict[str, str]] = {
    "gates": {
        "name": "Управление воротами",
        "description": "Открытие, закрытие, блокировка автоматических ворот",
        "icon": "gate",
    },
    "light": {
        "name": "Управление освещением",
        "description": "Включение, выключение, регулировка яркости",
        "icon": "light",
    },
    "cameras": {
        "name": "Видеонаблюдение",
        "description": "Удалённое наблюдение, запись видео",
        "icon": "camera",
    },
    "custom_devices": {
        "name": "Пользовательские устройства",
        "description": "Подключение устройств партнёров по стандартным протоколам",
        "icon": "plug",
    },
    "scripts": {
        "name": "Сценарии автоматизации",
        "description": "Программирование поведения системы",
        "icon": "script",
    },
}
