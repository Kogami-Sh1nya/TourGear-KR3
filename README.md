# Система учета туристического снаряжения TourGear

КР3 — ПР9–11.

## Назначение

Автоматизация учета инвентаря туристического клуба, получателей и выдач.
Веб-приложение Django с ORM, административной панелью, формами и валидацией. Консоль и прямой SQL сохранены как предыдущие этапы.

## Целевая аудитория

- Кладовщики и сотрудники пункта выдачи.
- Руководители туристических клубов и организаторы походов.
- Туристы, получающие снаряжение.

## Предметная область

Каждый физический экземпляр имеет уникальный инвентарный номер.
Масса измеряется в граммах, цена за день — в целых рублях.
Одна выдача связывает туриста и экземпляр на конкретную календарную дату.
Активная выдача блокирует повторную выдачу того же экземпляра на эту дату.
Отмена и завершение освобождают экземпляр. Неисправное снаряжение выдавать нельзя.

## Основные сущности

- Equipment — физический экземпляр снаряжения: название, номер, масса, цена, исправность.
- Tourist — получатель: имя и email.
- Loan — выдача: снаряжение, турист, дата и статус.

## Основные функции

Три функции ПР1 (rules.py):

| Функция | Назначение и параметры | Результат |
| --- | --- | --- |
| get_equipment_status(is_usable) | Название технического состояния по логическому признаку | Строка: «Исправно» или «На ремонте» |
| check_weight_limit(weight_grams, max_grams) | Проверка положительной массы и максимального допустимого веса | True или False |
| format_daily_price(daily_price) | Формирование понятной цены за сутки | Строка, например «350 руб. / день» |

Методы Equipment.status_label(), Equipment.is_suitable_for() и Equipment.price_label()
используют эти функции. В консольном меню просмотр и отбор по массе
вызывают методы объектов.

Дополнительно реализованы:

- Просмотр, поиск, сортировка и отбор снаряжения по массе в консоли.
- Добавление экземпляра и туриста в JSON.
- Создание, отмена и завершение выдачи в консоли.
- Веб-каталог, карточки, поиск, доступность на дату, журнал и статистика.
- Создание и редактирование объектов в веб-формах; фильтры и пагинация выдач.
- Административная панель, проверка данных, загрузка фото снаряжения.

## План развития

Этапы развития проекта:
- разработка веб-приложения — реализовано к текущей КР.
- подключение базы данных SQLite — реализовано к текущей КР.
- переход на Django ORM и формы — реализовано к текущей КР.
- реализация пользователей и разграничение прав — планируется.
- разработка API — планируется.
- контейнеризация приложения — планируется.
- настройка CI/CD — планируется.

## Объектная модель (ПР3)

Обычные Python-классы находятся в models/. Они используются консольным
приложением; каждый экземпляр имеет собственное состояние.

| Класс и файл | Атрибуты | Методы |
| --- | --- | --- |
| Equipment, models/equipment.py | id, name, inventory_code, weight_grams, daily_price, _is_usable | __init__, is_usable (property), mark_damaged, is_suitable_for, status_label, price_label, from_data (classmethod), __str__, to_dict |
| Tourist, models/tourist.py | id, name, email | __init__, from_data (classmethod), __str__, to_dict |
| Loan, models/loan.py | id, equipment, tourist, loan_date, _status, STATUSES (атрибут класса) | __init__, status (property), is_active, cancel, complete, __str__, to_dict |

Конструкторы проверяют переданные значения; __str__ задает читаемое
представление объекта. from_data восстанавливает Equipment и Tourist из словаря.
to_dict переводит объекты в формат, подходящий для JSON. Свойства is_usable и
status дают доступ к внутреннему состоянию; методы mark_damaged, cancel и
complete меняют его. Loan хранит ссылки на Equipment и Tourist
(отношение «содержит»). Связи восстанавливает storage.load_all.

services.py реализует сценарии:

| Функция | Назначение |
| --- | --- |
| find_equipment | Поиск по названию или номеру |
| sort_equipment | Сортировка по цене и названию |
| filter_by_weight | Отбор по массе через is_suitable_for |
| is_available | Проверка исправности и активных выдач на дату |
| create_loan | Создание выдачи при наличии получателя и свободного экземпляра |
| cancel_loan | Отмена активной выдачи |
| add_equipment | Добавление экземпляра с уникальным номером |
| add_tourist | Добавление получателя с уникальным email |

main.py связывает ввод пользователя с сервисами; storage.py читает и сохраняет
JSON. utils.py проверяет даты и положительные числа.

Веб-часть использует отдельные классы Django ORM, наследующие models.Model:
equipment/models.py, tourists/models.py, loans/models.py. ORM сам восстанавливает
объекты из БД. Методы Equipment.is_suitable_for, status_label, price_label
сохраняют правила ПР1; шаблоны вызывают два последних. Loan.is_active, cancel
и complete управляют статусом; clean проверяет исправность и конфликт дат.
Tourist имеет __str__. JSON-модели не являются таблицами ORM.

## Модели базы данных

| Модель | Поля и типы |
| --- | --- |
| Equipment | id (PK), name и inventory_code (CharField, номер unique), weight_grams и daily_price (PositiveIntegerField), is_usable (BooleanField), slug (SlugField, unique), image (ImageField, необязательное) |
| Tourist | id (PK), name (CharField), email (EmailField, unique) |
| Loan | id (PK), equipment и tourist (ForeignKey, PROTECT), loan_date (DateField), status (CharField, TextChoices), comment (TextField) |

Один Equipment или Tourist может участвовать во многих Loan.
Ограничения базы: положительная масса, допустимый статус, не более одной
активной выдачи экземпляра на дату. Связанные объекты защищены от удаления.

## Технологии и структура проекта

- Python 3.12; pytest и flake8.
- main.py — консольное меню; rules.py — функции ПР1.
- models/ — классы ПР3; services.py — бизнес-логика; storage.py, utils.py — работа с данными.
- data/ — демонстрационные данные JSON; tests/ — тесты.
- requirements.txt — зависимости; pytest.ini — параметры тестирования.
- Django, SQLite, HTML/CSS/JS; tourgear_web/ — настройки и URL; homepage/, equipment/, tourists/, loans/ — приложения.
- templates/ и static/ — шаблоны и статические ресурсы; db/ и sql/ — прямой SQL ПР7.
- ORM, migrations/, admin.py, forms.py, loans/queries.py и loans/querysets.py; media/ — загрузки; Pillow и Django Debug Toolbar.

## Страницы

| Адрес | Назначение |
| --- | --- |
| / | Главная и последние выдачи |
| /equipment/ | Снаряжение, поиск, переход к добавлению |
| /equipment/item/tg-001/ | Карточка по slug с фото и историей |
| /equipment/1/ | Совместимый адрес, перенаправление на slug |
| /equipment/create/ и /equipment/1/edit/ | Создание и изменение снаряжения |
| /equipment/available/?date=2030-06-15 | Свободные экземпляры |
| /loans/ | Фильтры, сортировка, 5 записей на страницу |
| /loans/create/ и /loans/1/edit/ | Создание и изменение выдачи |
| /loans/1/ | Карточка с кнопками отмены и завершения |
| /tourists/ | Получатели, создание и редактирование |
| /statistics/ | Статистика ORM |
| /admin/ | Административная панель |

POST /loans/1/cancel/ отменяет, POST /loans/1/complete/ завершает выдачу.
GET на этих адресах возвращает 405 и ничего не меняет. Все POST-формы с CSRF.
Фильтры: q, date, equipment, tourist, status, sort, page.
Допустимые sort: date, -date, equipment, tourist. Они сохраняются в пагинации.

## ORM и формы

ПР9: модели Equipment, Tourist и Loan, связи PROTECT/related_name,
миграции, безопасный перенос и 20 отдельных выражений O01–O20 в loans/queries.py.
ПР10: TextChoices ACTIVE/CANCELLED/COMPLETED, менеджер LoanQuerySet,
Admin с поиском, фильтрами, автодополнением и inline; slug и get_absolute_url;
контекстный процессор. Значения статусов при переходе на TextChoices не менялись,
поэтому преобразование данных статуса не требовалось. Миграция 0002 заполняет
slug до введения NOT NULL; 0003 добавляет ImageField.
GeneratedField не используется: дополнительного сохраняемого вычисляемого
показателя в выбранной модели нет.
ПР11: LoanFilterForm (Form), LoanForm (ModelForm), EquipmentForm, TouristForm.
Дата в прошлом отклоняется для новой или измененной даты; историческую дату
можно сохранить без изменения. Проверка занятости исключает текущую запись.
Статус исключен из полей формы, отмена и завершение вызывают методы модели.
Уникальный индекс защищает от двух активных выдач на один день даже при
конкурирующем сохранении; ошибка записи возвращается в форму.
Модель clean проверяет исправность и конфликты также в Admin.

Загрузка изображения: «Снаряжение → Редактировать → Изображение → Сохранить».
В ModelForm поля явно перечислены, enctype=multipart/form-data и request.FILES
передаются. ImageField и Pillow проверяют содержимое, форма — размер до 5 МБ.
Файлы находятся в media/equipment/, CSS/JS/декоративные ресурсы — в static/.
В настройках MEDIA_URL и MEDIA_ROOT, выдача медиа настроена для DEBUG.

## Анализ SQL

```powershell
.\.venv\Scripts\python.exe manage.py profile_queries
$env:TOURGEAR_TOOLBAR="1"
.\.venv\Scripts\python.exe manage.py runserver
```

Откройте /loans/ через 127.0.0.1, выберите SQL в Django Debug Toolbar.
Панель появляется при DEBUG=True и TOURGEAR_TOOLBAR=1.
После проверки: `Remove-Item Env:TOURGEAR_TOOLBAR`.
Профилирование 14 выдач: 29 SQL без select_related и 1 с select_related.
Это измерение только обхода выдач и связанных сущностей, не всей страницы.
Для полной страницы счетчик включает пагинацию, формы и общий контекст.
В тестах однозапросный обход дополнительно проверяется assert_num_queries.

```powershell
.\.venv\Scripts\python.exe manage.py showmigrations
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
```

## Запуск в Windows PowerShell

Откройте именно папку project, содержащую requirements.txt и main.py.
Первичная установка (при уже существующем рабочем .venv повторять не надо):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

В Linux/macOS замените путь к интерпретатору на .venv/bin/python.
Консоль доступна на всех этапах:

```powershell
.\.venv\Scripts\python.exe main.py
```

Для веб-версии при первом запуске: если отсутствует исходная
data/tourgear.sqlite, сначала выполните
`.\.venv\Scripts\python.exe -m db.import_json`.
Затем создайте целевую базу ORM и импортируйте данные:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py import_legacy

.\.venv\Scripts\python.exe manage.py createsuperuser
```

Для повторного запуска импорт и создание суперпользователя не нужны.
```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py runserver
```

Откройте http://127.0.0.1:8000/. Админка: /admin/.
Турист — получатель, а не аккаунт; публичные формы предназначены для локальной работы кладовщика.

Остановка сервера: Ctrl+C. JSON, legacy SQLite и ORM — разные хранилища, автоматической синхронизации нет.

## Демонстрационные данные

8 экземпляров, 4 туриста, 14 выдач. На 2030-06-15 TG-001 занят,
TG-003 свободен после отмены, TG-006 свободен после завершения,
TG-008 неисправен. Демо-файлы позволяют проверить правила выдачи.

## Тестирование

```powershell
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m flake8 .
```

```powershell
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
```

## История и репозиторий

Файл history.bundle содержит историю предыдущих этапов. Просмотр:

```powershell
git clone history.bundle ../tourgear-history
cd ../tourgear-history
git log --oneline --decorate
git tag
```

Текущие исправления в распакованной папке нужно коммитить отдельно:
history.bundle не обновляется автоматически.

Репозиторий: [ССЫЛКА НА ВАШ РЕПОЗИТОРИЙ, ЕСЛИ СОЗДАН].
Для загрузки опубликованного репозитория: git clone <адрес репозитория>,
затем перейти в каталог с requirements.txt и выполнить команды запуска выше.

## Автор

[ФИО студента], [группа].
