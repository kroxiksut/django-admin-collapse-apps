# django-admin-collapse-apps

[![CI](https://github.com/kroxiksut/django-admin-collapse-apps/actions/workflows/ci.yml/badge.svg)](https://github.com/kroxiksut/django-admin-collapse-apps/actions/workflows/ci.yml)
[![PyPI version](https://img.shields.io/pypi/v/django-admin-collapse-apps.svg)](https://pypi.org/project/django-admin-collapse-apps/)
[![Python versions](https://img.shields.io/pypi/pyversions/django-admin-collapse-apps.svg)](https://pypi.org/project/django-admin-collapse-apps/)
[![Django versions](https://img.shields.io/badge/Django-4.2%20%7C%205.0%20%7C%205.1%20%7C%205.2%20%7C%206.0-092E20.svg)](https://www.djangoproject.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Latest on Django Packages](https://img.shields.io/badge/Django%20Packages-django--admin--collapse--apps-8c3c26.svg)](https://djangopackages.org/packages/p/django-admin-collapse-apps/)

**Сворачиваемые группы приложений в стандартном сайдбаре админки Django — без темы, без jQuery, без серверного состояния.**

[English](README.md) · 📖 **Русский**

`django-admin-collapse-apps` добавляет небольшую кнопку-переключатель к каждой
группе приложений в стандартном сайдбаре админки Django (и в списке приложений
на дашборде), чтобы вы могли сворачивать редко используемые приложения. Пакет
**дополняет** штатный сайдбар, а не заменяет его, и остаётся полностью рабочим
при отключённом JavaScript.

| Развёрнуто | Свёрнуто |
| :---: | :---: |
| ![Сайдбар админки со всеми развёрнутыми группами](https://raw.githubusercontent.com/kroxiksut/django-admin-collapse-apps/main/docs/assets/admin-sidebar-expanded.png) | ![Сайдбар админки со свёрнутыми Catalog и Orders](https://raw.githubusercontent.com/kroxiksut/django-admin-collapse-apps/main/docs/assets/admin-sidebar-collapsed.png) |

## Возможности

- **Работает без настройки.** Установите приложение — и у каждой подходящей группы появится переключатель.
- **Не вмешивается.** Сохраняет структуру сайдбара, права доступа, порядок и поиск Django без изменений.
- **Запоминает выбор.** Состояние сворачивания хранится в одной cookie браузера.
- **Прогрессивное улучшение.** Без JavaScript сайдбар остаётся полностью развёрнутым и рабочим.
- **Доступность.** Настоящие кнопки `<button>` с синхронизированными `aria-expanded` / `aria-controls`, поддержкой клавиатуры и видимым фокусом.
- **Совместимо с поиском.** Поиск по сайдбару по-прежнему показывает модели внутри свёрнутых групп, а затем восстанавливает ваше состояние.
- **Настраиваемо.** Работает со светлой и тёмной темами админки; несколько неймспейснутых CSS-переменных позволяют перестилизовать переключатель.

### Чего пакет намеренно не делает

- Не заменяет полный шаблон сайдбара админки.
- Не добавляет jQuery, иконочные шрифты, CDN-ресурсы или иные фронтенд-зависимости.
- Не хранит состояние на сервере (в MVP — только одна cookie).
- Не трогает права доступа, порядок моделей и брендинг вашего проекта.

## Требования

- Python 3.10 – 3.14
- Django 4.2, 5.0, 5.1, 5.2 или 6.0

## Установка

```console
python -m pip install django-admin-collapse-apps
```

Добавьте приложение в `INSTALLED_APPS` **перед** `django.contrib.admin`, чтобы
Django обнаружил расширение шаблона `admin/base_site.html` из пакета:

```python
INSTALLED_APPS = [
    "django_admin_collapse_apps",
    "django.contrib.admin",
    # ...
]
```

Готово. Откройте любую страницу админки — у каждой группы приложений в сайдбаре
теперь есть переключатель. Дополнительная настройка не требуется.

## Настройка

По умолчанию сворачиваются все группы приложений. Чтобы ограничить переключатели
конкретными приложениями, задайте `ADMIN_COLLAPSE_APPS` — список **меток
приложений** (app labels):

```python
ADMIN_COLLAPSE_APPS = ["auth", "orders", "catalog"]
```

Правила нормализации:

| Значение | Результат |
| --- | --- |
| не задано / `None` / `[]` / `()` | сворачиваются все приложения сайдбара |
| `list` / `tuple` меток приложений | сворачиваются только указанные |
| обычная строка вроде `"auth"` | **недопустимо** — не разбивается на символы |
| пустые записи или из одних пробелов | **недопустимо** |

Метки очищаются от окружающих пробелов и дедуплицируются (остаётся первое
вхождение). Недопустимые значения безопасно откатываются к поведению «все
приложения», а система проверок Django сообщает о проблеме как
`django_admin_collapse_apps.E001` при запуске `manage.py check`.

> **Подсказка:** метка приложения — это сегмент в URL админки: `/admin/auth/user/`
> относится к приложению `auth`, а `/admin/support/ticket/` — к `support`.
> Используйте именно app label, а не отображаемое имя или путь импорта.

Если указать метку приложения, которого нет в `INSTALLED_APPS`, система проверок
Django сообщит об этом предупреждением (`django_admin_collapse_apps.W001`) —
такая запись просто никогда не совпадёт с группой сайдбара.

### Несколько админок на одном домене

Состояние сворачивания хранится в одной cookie с именем
`django_admin_collapsed_apps`. Если на одном домене работает несколько экземпляров
админки (например, под разными префиксами путей) и нужно, чтобы каждый хранил
своё состояние, задайте пространство имён для cookie:

```python
ADMIN_COLLAPSE_APPS_COOKIE_NAMESPACE = "backoffice"
```

Тогда cookie будет называться `django_admin_collapsed_apps_backoffice`.
Пространство имён — короткий токен из ASCII-букв, цифр, дефиса или подчёркивания
(1–64 символа); недопустимое значение сообщается как
`django_admin_collapse_apps.W002` и безопасно откатывается к имени cookie по
умолчанию.

## Как это работает

1. Настройка один раз нормализуется на сервере в небольшой JSON
   (`{mode, allApps, appLabels}`), который шаблон `admin/base_site.html` из пакета
   выводит в элемент `<script type="application/json">`.
2. Рантайм на чистом JavaScript читает этот JSON и работает только со
   стандартными контейнерами списков приложений Django: `#nav-sidebar` на
   страницах моделей и `#content-main` на дашборде (определяется по классу
   `dashboard` у `body`, поэтому работает на Django 4.2 – 6.0). На остальных
   страницах он молча завершается.
3. Он вставляет по одному доступному переключателю на подходящую группу,
   восстанавливает состояние из cookie `django_admin_collapsed_apps` и
   поддерживает эту cookie в актуальном состоянии при сворачивании и разворачивании.

Cookie хранит только метки приложений через запятую, использует `SameSite=Lax`
(и добавляет `Secure` на HTTPS) и удаляется полностью, когда ничего не свёрнуто.

## Кастомизация переключателя

Стайлшит предоставляет неймспейснутые CSS-переменные. Переопределяйте их в своём
CSS админки (подключённом после стайлшита пакета):

```css
:root {
    --django-admin-collapse-apps-toggle-color: currentColor;
    --django-admin-collapse-apps-toggle-expanded-symbol: "▾";
    --django-admin-collapse-apps-toggle-collapsed-symbol: "▸";
    --django-admin-collapse-apps-toggle-focus-ring: currentColor;
    --django-admin-collapse-apps-toggle-focus-ring-width: 2px;
    --django-admin-collapse-apps-toggle-focus-ring-offset: 2px;
    --django-admin-collapse-apps-toggle-float: right;
    --django-admin-collapse-apps-toggle-margin-inline-start: 0.5rem;
    --django-admin-collapse-apps-toggle-margin-inline-end: 0;
}
```

Например, чтобы использовать ASCII-символы или разместить переключатель перед
именем приложения:

```css
:root {
    --django-admin-collapse-apps-toggle-expanded-symbol: "v";
    --django-admin-collapse-apps-toggle-collapsed-symbol: ">";
    --django-admin-collapse-apps-toggle-float: left;
    --django-admin-collapse-apps-toggle-margin-inline-start: 0;
    --django-admin-collapse-apps-toggle-margin-inline-end: 0.35rem;
}
```

Стайлшит ограничен селекторами `#nav-sidebar`, `body.dashboard #content-main` и
собственными классами пакета, а также учитывает `prefers-reduced-motion` и
`forced-colors`.

## Свой `admin/base_site.html`

Если ваш проект уже переопределяет `admin/base_site.html` и сохраняет блоки
`extrahead`/`extrastyle` через `{{ block.super }}`, ассеты пакета всё равно
подхватываются автоматически. Если же ваш шаблон полностью владеет этими блоками,
подключите ассеты явно:

```django
{% extends "admin/base_site.html" %}
{% load django_admin_collapse_apps %}

{% block extrahead %}
{{ block.super }}
{% collapse_apps_assets %}
{% endblock %}
```

`collapse_apps_assets` выводит стайлшит, JSON-конфиг и скрипт вместе. Для более
точного размещения доступны низкоуровневые теги `collapse_apps_stylesheet`,
`collapse_apps_config_script` и `collapse_apps_javascript`. Не копируйте полный
шаблон сайдбара Django только ради подключения этого пакета.

## Сторонние темы админки

Пакет расширяет **встроенный** сайдбар админки Django, а не заменяет его.
Совместимость со сторонней темой зависит от того, как она отображает навигацию:

- **Темы, сохраняющие стандартную разметку сайдбара** (nav `#nav-sidebar` с
  группами `app-<label>` и/или список приложений `body.dashboard #content-main`),
  работают как есть — например, темы, которые лишь перекрашивают стандартную
  админку через CSS.
- **Темы, заменяющие сайдбар** собственным компонентом навигации (например,
  Jazzmin, кастомная навигация django-admin-interface, Grappelli, Unfold),
  выводят другой DOM, поэтому рантайм не находит подходящих групп и молча
  завершается. Тему это не ломает, но и сворачивать нечего. У таких тем обычно
  есть собственная функция сворачивания меню — используйте её.

Если тема лишь переопределяет `admin/base_site.html`, сохраните блоки
`extrahead`/`extrastyle` Django (или подключите ассеты явно, как показано выше),
и стандартный сайдбар продолжит работать. Рантайм идемпотентен и ограничен
собственными DOM-хуками пакета, поэтому его безопасно оставлять включённым, даже
если на странице нет сворачиваемых групп.

## Устранение неполадок

### Переключатели не появляются

Убедитесь, что `django_admin_collapse_apps` стоит в `INSTALLED_APPS` **до**
`django.contrib.admin`. Именно этот порядок обеспечивает подключение шаблонов
админки и статики пакета.

### Я использую свой `admin/base_site.html`

Сохраните `{{ block.super }}` в блоках `extrahead` и `extrastyle` либо подключите
ассеты явно через `{% collapse_apps_assets %}` (см.
[Свой `admin/base_site.html`](#свой-adminbase_sitehtml)).

### В продакшене нет статики

Выполните `python manage.py collectstatic` и проверьте, что раздача статики
отдаёт `django_admin_collapse_apps/css/collapse_apps.css` и
`django_admin_collapse_apps/js/collapse_apps.js`. Команда
`python manage.py findstatic django_admin_collapse_apps/js/collapse_apps.js`
должна вывести путь.

### Текст aria-label / всплывающей подсказки на английском

Доступная подпись и подсказка переключателя сейчас только на английском
(«Expand …» / «Collapse …»); видимый элемент — нейтральный к языку символ. Полная
локализация запланирована на будущий релиз.

## Демо-проект

В репозитории есть небольшой демо-проект (`catalog`, `orders`, `support`,
`reports` и стандартное приложение `auth`) для ручной проверки и скриншотов:

```console
python demo/manage.py migrate --run-syncdb
python demo/bootstrap_demo.py
python demo/manage.py runserver
```

Войдите на http://127.0.0.1:8000/admin/ с логином `admin` / `admin`. Режим по
умолчанию (`demo_project.settings.all_apps`) делает сворачиваемыми все
приложения; `demo_project.settings.selected_apps` ограничивает переключатели
приложениями `catalog` и `orders`.

## Разработка

```console
python -m pip install -e ".[quality]"
python -m ruff check .        # линтер
npm run check:js              # проверка синтаксиса JavaScript (Node --check)
python -m pytest              # тесты (Django настраивается сам, без плагина)
python -m build               # сборка wheel + sdist
```

Набор тестов ориентирован на поведение: нормализация настройки, рендеринг
шаблонных тегов, сквозная интеграция с админкой, демо-проект, метаданные пакета
и небольшой набор проверок статических ассетов.

## Инструкции для ИИ

Подключаете пакет с помощью ИИ-агента? Направьте его на
[`docs/ai/`](docs/ai/README.ru.md) — краткие англоязычные гайды по интеграции,
внешнему виду и браузерному слою, написанные для ИИ-инструментов.

## Лицензия

MIT — см. [LICENSE](LICENSE).
