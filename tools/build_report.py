from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "report" / "RGZ_variant_9_report.docx"


def set_cell_text(cell, text, bold=False):
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)


def add_field(paragraph, field_code, display_text="Обновите поле для отображения содержания"):
    run = paragraph.add_run()
    fld_char = OxmlElement("w:fldChar")
    fld_char.set(qn("w:fldCharType"), "begin")
    run._r.append(fld_char)

    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = field_code
    run._r.append(instr_text)

    fld_char = OxmlElement("w:fldChar")
    fld_char.set(qn("w:fldCharType"), "separate")
    run._r.append(fld_char)

    text = OxmlElement("w:t")
    text.text = display_text
    run._r.append(text)

    fld_char = OxmlElement("w:fldChar")
    fld_char.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char)


def configure_document(document):
    section = document.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)
    section.different_first_page_header_footer = True

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer.paragraph_format.first_line_indent = Cm(0)
    add_field(footer, "PAGE", "1")

    styles = document.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(14)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.first_line_indent = Cm(1.25)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)

    for style_name in ["Heading 1", "Heading 2", "Heading 3"]:
        style = styles[style_name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.font.bold = True
        style.font.color.rgb = None
        style.paragraph_format.space_before = Pt(0)
        style.paragraph_format.space_after = Pt(0)
        style.paragraph_format.first_line_indent = Cm(0)

    styles["Heading 1"].font.size = Pt(16)
    styles["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    styles["Heading 2"].font.size = Pt(14)
    styles["Heading 2"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    styles["Heading 3"].font.size = Pt(14)
    styles["Heading 3"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT


def p(document, text="", style=None, align=None, bold=False):
    paragraph = document.add_paragraph(style=style)
    paragraph.paragraph_format.first_line_indent = Cm(0) if style else Cm(1.25)
    paragraph.paragraph_format.line_spacing = 1.5
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    if align is not None:
        paragraph.alignment = align
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    return paragraph


def title_page(document):
    for text in [
        "Факультет бизнеса",
        "Кафедра экономической информатики",
        "",
        "",
        "РАСЧЕТНО-ГРАФИЧЕСКОЕ ЗАДАНИЕ",
        "по дисциплине «Разработка программных приложений»",
        "Тема: «Разработка WEB приложения для учета финансов»",
        "Вариант 9",
    ]:
        paragraph = p(document, text, align=WD_ALIGN_PARAGRAPH.CENTER, bold=text.startswith("РАСЧЕТНО"))
        paragraph.paragraph_format.first_line_indent = Cm(0)

    for _ in range(5):
        p(document, "")

    table = document.add_table(rows=4, cols=2)
    table.autofit = True
    rows = [
        ("Выполнил:", "____________________________"),
        ("Группа:", "____________________________"),
        ("Проверил:", "____________________________"),
        ("Город, год:", "Новосибирск, 2026"),
    ]
    for row, values in zip(table.rows, rows):
        set_cell_text(row.cells[0], values[0])
        set_cell_text(row.cells[1], values[1])

    document.add_page_break()


def toc(document):
    heading = p(document, "Содержание", style="Heading 1")
    heading.paragraph_format.first_line_indent = Cm(0)
    add_field(document.add_paragraph(), 'TOC \\o "1-3" \\h \\z \\u', "")
    entries = [
        ("Введение", "3"),
        ("1 Описание используемых технологий", "3"),
        ("1.1 Язык программирования и framework", "3"),
        ("1.2 База данных PostgreSQL", "3"),
        ("1.3 Внешний сервис валют", "4"),
        ("1.4 Структура проекта", "4"),
        ("2 Описание выполненной работы", "6"),
        ("2.1 Общая функциональность", "6"),
        ("2.2 Реализация варианта 9", "6"),
        ("2.3 Алгоритм обработки /operations", "7"),
        ("2.4 Тестирование и запуск", "7"),
        ("Заключение", "7"),
        ("Список использованных источников", "8"),
        ("Приложение А Исходный код", "9"),
    ]
    for name, page in entries:
        paragraph = p(document, "")
        paragraph.paragraph_format.first_line_indent = Cm(0)
        paragraph.paragraph_format.tab_stops.add_tab_stop(Cm(15.5))
        run = paragraph.add_run(f"{name}\t{page}")
        run.font.name = "Times New Roman"
        run.font.size = Pt(14)
    document.add_page_break()


def add_heading(document, text, level=1):
    paragraph = document.add_heading(text, level=level)
    paragraph.paragraph_format.first_line_indent = Cm(0)
    paragraph.paragraph_format.line_spacing = 1.5
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    return paragraph


def add_table(document, headers, rows):
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], header, bold=True)
    for row_values in rows:
        row = table.add_row()
        for i, value in enumerate(row_values):
            set_cell_text(row.cells[i], str(value))
    return table


def code_block(document, path, limit=None):
    full_path = ROOT / path
    text = full_path.read_text(encoding="utf-8")
    if limit:
        lines = text.splitlines()[:limit]
        text = "\n".join(lines)
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.first_line_indent = Cm(0)
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = paragraph.add_run(text)
    run.font.name = "Courier New"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
    run.font.size = Pt(8)


def body(document):
    add_heading(document, "Введение")
    p(document, "Целью расчетно-графического задания является разработка WEB-приложения для учета личных финансов. Приложение должно обеспечивать регистрацию пользователя, добавление финансовых операций, просмотр операций в выбранной валюте и взаимодействие с внешним сервисом курсов валют.")
    p(document, "В соответствии с индивидуальным вариантом 9 реализована сортировка вывода операций по возрастанию или убыванию. Пользователь выбирает режим сортировки на странице операций, после чего backend получает данные из таблицы operations с учетом выбранного порядка и передает результат в Jinja-шаблон.")
    p(document, "Разработка выполнена с учетом требований методических указаний: используется база данных PostgreSQL, frontend реализован через Jinja-шаблоны, а внешний сервис валют оформлен как отдельный Flask-сервер с маршрутом /rate.")

    add_heading(document, "1 Описание используемых технологий")
    add_heading(document, "1.1 Язык программирования и framework", 2)
    p(document, "Основной язык реализации - Python. Он выбран благодаря развитой экосистеме для web-разработки, удобной работе с PostgreSQL и простоте сопровождения учебных проектов. В качестве web-framework использован Flask, который позволяет явно описывать маршруты, обработчики HTTP-запросов и правила формирования ответов.")
    p(document, "Flask хорошо подходит для данного задания, так как приложение имеет ограниченный набор страниц и API-методов. Jinja входит в стандартную связку Flask и используется для генерации HTML-страниц регистрации, авторизации, добавления операций и просмотра списка операций.")

    add_heading(document, "1.2 База данных PostgreSQL", 2)
    p(document, "PostgreSQL используется как основное хранилище данных. В проекте созданы две таблицы: users для учетных записей и operations для финансовых операций. Связь между таблицами реализована через внешний ключ operations.user_id, что позволяет хранить операции отдельно для каждого пользователя.")
    add_table(
        document,
        ["Таблица", "Назначение", "Ключевые поля"],
        [
            ("users", "Хранение зарегистрированных пользователей", "id, name, password_hash"),
            ("operations", "Хранение доходных и расходных операций", "id, date, sum, user_id, type_operation"),
        ],
    )

    add_heading(document, "1.3 Внешний сервис валют", 2)
    p(document, "По заданию при выборе USD или EUR backend должен обратиться к внешнему сервису. В проекте этот сервис выделен в модуль finance_app.rate_service. Он принимает GET-запрос /rate с параметром currency и возвращает JSON с курсом. Для некорректной валюты возвращается код 400 и сообщение UNKNOWN CURRENCY.")
    p(document, "Курсы заданы статически, что соответствует методическим указаниям. Такой подход упрощает запуск проекта и исключает зависимость от сторонних публичных API.")

    add_heading(document, "1.4 Структура проекта", 2)
    add_table(
        document,
        ["Файл или каталог", "Назначение"],
        [
            ("finance_app/app.py", "Основное Flask-приложение и маршруты"),
            ("finance_app/rate_service.py", "Отдельный сервис получения курсов валют"),
            ("finance_app/services.py", "Функции нормализации сортировки, валюты и конвертации"),
            ("finance_app/templates", "Jinja-шаблоны страниц"),
            ("schema.sql", "SQL-схема базы данных"),
            ("docker-compose.yml", "Запуск PostgreSQL"),
            ("tests/test_services.py", "Проверки вспомогательных функций"),
        ],
    )

    document.add_page_break()
    add_heading(document, "2 Описание выполненной работы")
    add_heading(document, "2.1 Общая функциональность", 2)
    p(document, "Регистрация реализована маршрутом /reg. Клиент может отправить JSON-тело с логином и паролем или заполнить HTML-форму. Backend проверяет отсутствие пользователя с таким логином, хэширует пароль с помощью Werkzeug и сохраняет запись в таблицу users.")
    p(document, "Добавление операции выполняется через /add_operation. Пользователь вводит тип операции, сумму и дату. Backend проверяет авторизацию, корректность типа операции, положительность суммы и сохраняет данные в PostgreSQL.")
    p(document, "Просмотр операций выполняется через /operations. Маршрут принимает параметры currency и sort. Если выбрана валюта USD или EUR, приложение обращается к сервису курсов, получает rate и пересчитывает суммы из рублей в выбранную валюту.")

    add_heading(document, "2.2 Реализация варианта 9", 2)
    p(document, "Индивидуальная часть варианта 9 требует сортировки вывода операций по возрастанию или убыванию. В интерфейсе на странице операций добавлен выпадающий список с двумя значениями: «По убыванию» и «По возрастанию». Значение передается на backend через query-параметр sort.")
    p(document, "Для защиты SQL-запроса значение sort не подставляется напрямую. Функция normalize_sort возвращает только ASC или DESC. Любое неизвестное значение считается режимом DESC. Затем backend выполняет запрос к таблице operations с ORDER BY date и дополнительной сортировкой по id для устойчивого порядка при одинаковых датах.")
    add_table(
        document,
        ["Параметр", "Результирующий порядок", "Описание"],
        [
            ("sort=desc", "ORDER BY date DESC, id DESC", "Сначала новые операции"),
            ("sort=asc", "ORDER BY date ASC, id ASC", "Сначала старые операции"),
            ("другое значение", "ORDER BY date DESC, id DESC", "Безопасное значение по умолчанию"),
        ],
    )

    add_heading(document, "2.3 Алгоритм обработки /operations", 2)
    steps = [
        "Пользователь открывает страницу операций.",
        "Backend проверяет наличие user_id в сессии.",
        "Из query-параметров считываются currency и sort.",
        "currency нормализуется до RUB, USD или EUR.",
        "sort нормализуется до ASC или DESC.",
        "При выборе USD или EUR выполняется запрос во внешний сервис /rate.",
        "Из таблицы operations выбираются операции текущего пользователя с учетом ORDER BY.",
        "Суммы конвертируются из рублей в выбранную валюту.",
        "Jinja-шаблон отображает таблицу операций и выбранные параметры.",
    ]
    for i, step in enumerate(steps, start=1):
        p(document, f"{i}. {step}")

    add_heading(document, "2.4 Тестирование и запуск", 2)
    p(document, "Для запуска проекта подготовлены requirements.txt, .env.example и docker-compose.yml. PostgreSQL можно поднять командой docker compose up -d db, после чего схема создается командой python -m finance_app.init_db.")
    p(document, "Для проверки вспомогательной логики добавлены тесты normalize_sort, normalize_currency и convert_rubles. Они подтверждают, что сортировка не принимает произвольные SQL-фрагменты, неизвестная валюта заменяется на RUB, а конвертация округляется до двух знаков.")
    p(document, "Во время подготовки проекта была выполнена синтаксическая проверка модулей и ручная проверка сервисных функций. Полный запуск pytest требует установки зависимостей из requirements.txt в виртуальное окружение.")

    add_heading(document, "Заключение")
    p(document, "В ходе выполнения расчетно-графического задания разработано WEB-приложение для учета финансов. Реализованы регистрация, авторизация, добавление операций, просмотр операций в RUB, USD и EUR, внешний сервис курсов валют, а также индивидуальная функциональность варианта 9 - сортировка операций по возрастанию или убыванию.")
    p(document, "Проект оформлен так, чтобы его можно было развернуть локально: схема БД вынесена в schema.sql, PostgreSQL запускается через Docker Compose, а переменные окружения описаны в .env.example. Исходный код приложения и отчет размещены в репозитории.")

    add_heading(document, "Список использованных источников")
    sources = [
        "1. Документация Flask [Электронный ресурс]. URL: https://flask.palletsprojects.com/ (дата обращения: 26.05.2026).",
        "2. Документация PostgreSQL [Электронный ресурс]. URL: https://www.postgresql.org/docs/ (дата обращения: 26.05.2026).",
        "3. Документация Psycopg 3 [Электронный ресурс]. URL: https://www.psycopg.org/psycopg3/docs/ (дата обращения: 26.05.2026).",
        "4. Документация Jinja [Электронный ресурс]. URL: https://jinja.palletsprojects.com/ (дата обращения: 26.05.2026).",
    ]
    for source in sources:
        p(document, source)

    document.add_page_break()
    add_heading(document, "Приложение А Исходный код")
    add_heading(document, "А.1 SQL-схема базы данных", 2)
    code_block(document, Path("schema.sql"))
    add_heading(document, "А.2 Основные маршруты приложения", 2)
    code_block(document, Path("finance_app/app.py"), limit=180)
    add_heading(document, "А.3 Сервисные функции", 2)
    code_block(document, Path("finance_app/services.py"))
    add_heading(document, "А.4 Внешний сервис валют", 2)
    code_block(document, Path("finance_app/rate_service.py"))


def main():
    OUT.parent.mkdir(exist_ok=True)
    document = Document()
    configure_document(document)
    title_page(document)
    toc(document)
    body(document)
    document.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
