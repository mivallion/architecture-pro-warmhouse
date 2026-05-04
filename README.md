# Задание 1. Анализ и планирование

### 1. Описание функциональности монолитного приложения

**Управление отоплением:**

- Пользователи могут удалённо управлять отоплением в своих домах.
- Система может регистрировать новые датчики при включении специалистом. 

**Мониторинг температуры:**

- Пользователи могут просматривать текущую температуру в своих домах через веб-интерфейс.
- Система получает данные о температуре с датчиков, установленных в домах.

### 2. Анализ архитектуры монолитного приложения

- **Язык программирования**: Go
- **База данных**: PostgreSQL
- **Архитектура**: Монолитная, все компоненты системы (обработка запросов, бизнес-логика, работа с данными) находятся в рамках одного приложения.
- **Взаимодействие**: Синхронное, запросы обрабатываются последовательно.
- **Масштабируемость**: Ограничена, так как монолит сложно масштабировать по частям.
- **Развертывание**: Требует остановки всего приложения.

### 3. Определение доменов и границы контекстов

- Домен "Управление устройствами"

### **4. Проблемы монолитного решения**

- Ограниченность масштабирования - в случае нагрузки на определенную часть системы придётся масштабировать всю систему.
- Сложность развертывания - не обойтись без даунтайма.
- Синхронное взаимодействие значительным образом сказывается на производительности - это может быть незаметно на 100 пользователях и 100 датчиках, но в случае расширения система очень скоро может упереться в потолок по RPS.
- Сложность внесения изменений - правки в одной части системы с высокой вероятностью могут повлиять на другие, на первый взгляд даже не связанные, части.

### 5. Визуализация контекста системы — диаграмма С4

## Диаграмма контекста (Context)

![context](out/schemas/ASIS/C4/context/context.png)

## Диаграмма контейнеров (Containers)
![container warmhouse](out/schemas/ASIS/C4/container_warmhouse/container_warmhouse.png)

## Диаграмма компонентов (Components)
![component](out/schemas/ASIS/C4/component_api/component_api.png)

# Задание 2. Проектирование микросервисной архитектуры

В этом задании вам нужно предоставить только диаграммы в модели C4. Мы не просим вас отдельно описывать получившиеся микросервисы и то, как вы определили взаимодействия между компонентами To-Be системы. Если вы правильно подготовите диаграммы C4, они и так это покажут.

## Диаграмма контекста (Context)

![container warmhouse](out/schemas/TODO/C4/context/context.png)

## Диаграмма контейнеров (Containers)

![container warmhouse](out/schemas/TODO/C4/container_warmhouse/container_warmhouse.png)

## Диаграмма компонентов (Components)

### Auth Service
![component auth](out/schemas/TODO/C4/component/component_auth_service/component_auth_service.png)

### Gates Service
![component gates](out/schemas/TODO/C4/component/component_gates_service/component_gates_service.png)

### Light Service
![component light](out/schemas/TODO/C4/component/component_light_service/component_light_service.png)

### Cameras Service
![component cameras](out/schemas/TODO/C4/component/component_cameras_service/component_cameras_service.png)

### Custom Devices Service
![component custom devices](out/schemas/TODO/C4/component/component_custom_devices_service/component_custom_devices_service.png)

### Scripts Service
![component scripts](out/schemas/TODO/C4/component/component_scripts_service/component_scripts_service.png)

### Telemetry Poller
![component poller](out/schemas/TODO/C4/component/component_telemetry_poller/component_telemetry_poller.png)

### Device Gateway
![component device gateway](out/schemas/TODO/C4/component/component_device_gateway/component_device_gateway.png)

### Temperature Service — текущее состояние (Go-монолит)
![component temperature current](out/schemas/TODO/C4/component/component_temperature_service_current/component_temperature_service_current.png)

### Temperature Service — целевое состояние (Python, после миграции)
![component temperature target](out/schemas/TODO/C4/component/component_temperature_service/component_temperature_service.png)

## Диаграмма кода (Code)

### Gates Service — Control Router
![code gates ctrl](out/schemas/TODO/C4/code/gates/code_gates_ctrl_router/code_gates_ctrl_router.png)

### Gates Service — Management Router
![code gates mgmt](out/schemas/TODO/C4/code/gates/code_gates_mgmt_router/code_gates_mgmt_router.png)

### Gates Service — Query Router
![code gates query](out/schemas/TODO/C4/code/gates/code_gates_query_router/code_gates_query_router.png)

### Gates Service — Repository
![code gates repo](out/schemas/TODO/C4/code/gates/code_gates_repository/code_gates_repository.png)

### Gates Service — Telemetry Subscriber
![code gates telemetry](out/schemas/TODO/C4/code/gates/code_gates_telemetry_subscriber/code_gates_telemetry_subscriber.png)

### Gates Service — Usecase
![code gates usecase](out/schemas/TODO/C4/code/gates/code_gates_usecase/code_gates_usecase.png)

# Задание 3. Разработка ER-диаграммы

## ER-диаграмма

![er system](out/schemas/TODO/ER/er_system/er_system.png)


# Задание 4. Создание и документирование API

## 1. Тип API

Для взаимодействия микросервисов выбран **REST API** (HTTP/JSON) по следующим причинам:

- **Простота и стандартизация** — REST опирается на стандарты HTTP (методы, статус-коды, заголовки), что упрощает интеграцию и отладку.
- **Совместимость с API Gateway** — Nginx проксирует запросы и валидирует JWT через `auth_request`, что естественным образом работает с HTTP.
- **Горизонтальное масштабирование** — каждый сервис не имеет состояния (stateless), запросы балансируются на уровне Gateway.

Внутреннее асинхронное взаимодействие (телеметрия, команды устройствам) реализовано через **NATS JetStream** — брокер сообщений с поддержкой persistent-очередей и replay. Это позволяет:

- Отделить Poller и Device Gateway от бизнес-сервисов.
- Накапливать события телеметрии при временной недоступности потребителя.
- Масштабировать потребителей (queue groups) независимо от продюсеров.

## 2. Документация API

| Сервис | Спецификация |
|---|---|
| Auth Service | [openapi.yaml](schemas/TODO/openapi/auth/openapi.yaml) |
| Gates Service | [openapi.yaml](schemas/TODO/openapi/gates/openapi.yaml) |
| Light Service | [openapi.yaml](schemas/TODO/openapi/light/openapi.yaml) |
| Cameras Service | [openapi.yaml](schemas/TODO/openapi/cameras/openapi.yaml) |
| Custom Devices Service | [openapi.yaml](schemas/TODO/openapi/custom_devices/openapi.yaml) |
| Scripts Service | [openapi.yaml](schemas/TODO/openapi/scripts/openapi.yaml) |

# Задание 5. Работа с docker и docker-compose

Перейдите в apps.

Там находится приложение-монолит для работы с датчиками температуры. В README.md описано как запустить решение.

Вам нужно:

1) сделать простое приложение temperature-api на любом удобном для вас языке программирования, которое при запросе /temperature?location= будет отдавать рандомное значение температуры.

Locations - название комнаты, sensorId - идентификатор названия комнаты

```
	// If no location is provided, use a default based on sensor ID
	if location == "" {
		switch sensorID {
		case "1":
			location = "Living Room"
		case "2":
			location = "Bedroom"
		case "3":
			location = "Kitchen"
		default:
			location = "Unknown"
		}
	}

	// If no sensor ID is provided, generate one based on location
	if sensorID == "" {
		switch location {
		case "Living Room":
			sensorID = "1"
		case "Bedroom":
			sensorID = "2"
		case "Kitchen":
			sensorID = "3"
		default:
			sensorID = "0"
		}
	}
```

2) Приложение следует упаковать в Docker и добавить в docker-compose. Порт по умолчанию должен быть 8081

3) Кроме того для smart_home приложения требуется база данных - добавьте в docker-compose файл настройки для запуска postgres с указанием скрипта инициализации ./smart_home/init.sql

Для проверки можно использовать Postman коллекцию smarthome-api.postman_collection.json и вызвать:

- Create Sensor
- Get All Sensors

Должно при каждом вызове отображаться разное значение температуры

Ревьюер будет проверять точно так же.


# **Задание 6. Разработка MVP**

Необходимо создать новые микросервисы и обеспечить их интеграции с существующим монолитом для плавного перехода к микросервисной архитектуре. 

### **Что нужно сделать**

1. Создайте новые микросервисы для управления телеметрией и устройствами (с простейшей логикой), которые будут интегрированы с существующим монолитным приложением. Каждый микросервис на своем ООП языке.
2. Обеспечьте взаимодействие между микросервисами и монолитом (при желании с помощью брокера сообщений), чтобы постепенно перенести функциональность из монолита в микросервисы. 

В результате у вас должны быть созданы Dockerfiles и docker-compose для запуска микросервисов. 

## Эволюция архитектуры

### Масштабирование аутентификации

При росте нагрузки на AuthService узким местом станет обращение к PostgreSQL при каждом `auth_request` в Nginx (introspect на каждый запрос к защищённому эндпоинту). Для решения предлагается добавить слой кэширования на Redis:

1. **Кэширование результатов introspect** — Nginx уже кэширует на 1 секунду (`proxy_cache_valid 200 1s`), но при десятках тысяч RPS этого недостаточно. Redis позволит кэшировать `token → user_id` с TTL, равным оставшемуся времени жизни access-токена, сократив нагрузку на БД на порядки.
2. **Хранение refresh-токенов в Redis** — вместо PostgreSQL. Refresh-токены — это короткоживущие данные с простой структурой ключ-значение (`hash → user_id, expires_at`), что идеально ложится на Redis. При отзыве токена (logout) достаточно удалить ключ — без SQL-запросов и транзакций.
3. **Rate limiting** — Redis поддерживает атомарный `INCR` с TTL, что позволяет реализовать ограничение частоты login-запросов по IP/email без дополнительной инфраструктуры.

Миграция бесшовна: AuthService переключается на Redis для refresh-токенов, introspect-кэш заполняется автоматически, PostgreSQL остаётся источником истины для пользователей и домов.

### Депрекация монолита

Go-монолит (`app:8080`) в текущем виде обеспечивает только работу с датчиками температуры — единственную функциональность, которая существовала до перехода к микросервисам. Его роль сводится к обслуживанию `/api/v1/sensors/`, при этом:

- Он не участвует в асинхронном обмене через NATS — все новые сервисы общаются через брокер.
- Его кодовая база мала и не прирастает — новые типы устройств реализуются как самостоятельные Python-сервисы.
- Поддержка двух стеков (Go + Python) усложняет CI/CD и онбординг.

В связи с этим предлагается переписать функциональность управления температурными датчиками на Python (FastAPI + SQLAlchemy), аналогично остальным сервисам системы. Это позволит:

- Унифицировать технологический стек и отказаться от раздельного CI/CD pipeline для Go.
- Включить датчики температуры в общую модель телеметрии: NATS-подписчик `telemetry.temperature` сохраняет историю в таблицу `temperature_telemetry`, а `GET /{device_id}/telemetry` возвращает её наряду с другими типами устройств.
- Управлять датчиками через Device Gateway и Telemetry Poller, как это уже сделано для ворот, света, камер и кастомных устройств.

Процедура миграции: запустить Temperature Service на Python параллельно с монолитом, переключить Nginx `upstream monolith` на новый сервис, убедиться в корректности данных, после чего удалить монолит из docker-compose.

### Подключение нового типа устройств

Система спроектирована так, что добавление нового типа устройств (например, датчики влажности, розетки, замки) следует повторяемой процедуре. На примере добавления **датчиков влажности (humidity)**:

1. **Новый микросервис** `apps/humidity_service/` — создаётся по шаблону существующих (Gates, Light, Cameras): FastAPI + SQLAlchemy + NATS-subscriber. Содержит CRUD, команды устройства, подписку на `telemetry.humidity` и эндпоинт `GET /{device_id}/telemetry`.
2. **Схема в PostgreSQL** — `humidity` с таблицами `humidity_devices`, `humidity_command_log`, `humidity_telemetry`.
3. **Nginx** — добавить `upstream` и `location`:
   ```nginx
   upstream humidity_service { server humidity-service:8092; }
   location /api/v1/humidity/ { auth_request /_auth_introspect; ... proxy_pass http://humidity_service; }
   ```
4. **Mock API** — добавить эндпоинт в `mock_device_apis`, возвращающий случайные показания влажности.
5. **Telemetry Poller** — добавить `humidity` в список опрашиваемых типов устройств.
6. **Device Gateway** — добавить маппинг `commands.humidity` → HTTP-вызов мока.
7. **Модуль в каталоге** — добавить `humidity` в `MODULE_TYPES` AuthService.
8. **Prometheus** — добавить scrape-таргет для нового сервиса.

Таким образом, подключение нового типа устройств — это преимущественно копирование шаблона и конфигурация роутинга, без изменения существующих сервисов.