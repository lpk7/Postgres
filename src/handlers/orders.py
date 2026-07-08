from dataclasses import dataclass
from decimal import Decimal

from prompt_toolkit import prompt
from prompt_toolkit.completion import WordCompleter
from psycopg.rows import class_row
from rich.panel import Panel
from rich.table import Table

from console import console, render_error
from db import get_conn
from validators import ChoiceValidator, NonEmptyValidator, YesNoValidator, PositiveIntValidator
from commands import command, CATEGORY_PRODUCTS


@dataclass
class Order:
    id: int
    status: str
    total_amount: Decimal
    created_at: str
    warehouse_id: int
    warehouse_city: str
    created_by_username: str | None


@dataclass
class OrderItem:
    id: int
    order_id: int
    product_id: int
    product_name: str
    quantity: int
    price: Decimal


ORDER_STATUSES = ['unpublished', 'new', 'processing', 'pending', 'packing', 'shipped']
PUBLISHED_STATUSES = ['new', 'processing', 'pending', 'packing', 'shipped']


def _render_order(order: Order) -> None:
    table = Table(show_header=False, box=None, padding=(0, 2))

    table.add_column("Поле", style="bold cyan", width=15)
    table.add_column("Значение", style="white")

    table.add_row("ID", str(order.id))
    table.add_row("Статус", order.status)
    table.add_row("Сумма", f"{order.total_amount:.2f}")
    table.add_row("Дата создания", order.created_at)
    table.add_row("Склад", f"{order.warehouse_id} ({order.warehouse_city})")
    table.add_row("Создал", order.created_by_username or "N/A")

    panel = Panel(
        table,
        expand=False,
        title=f"[bold green]Заказ #{order.id}[/bold green]",
        border_style="green",
    )

    console.print(panel)


def _render_order_item(item: OrderItem) -> None:
    table = Table(show_header=False, box=None, padding=(0, 2))

    table.add_column("Поле", style="bold cyan", width=15)
    table.add_column("Значение", style="white")

    table.add_row("ID", str(item.id))
    table.add_row("Заказ", str(item.order_id))
    table.add_row("Товар", item.product_name)
    table.add_row("Количество", str(item.quantity))
    table.add_row("Цена за ед.", f"{item.price:.2f}")

    panel = Panel(
        table,
        expand=False,
        title=f"[bold green]Позиция заказа #{item.id}[/bold green]",
        border_style="green",
    )

    console.print(panel)


def get_warehouses():
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT id, city FROM catalog.warehouses ORDER BY id")
        return cur.fetchall()


def prompt_warehouse():
    warehouses = get_warehouses()
    if not warehouses:
        render_error("Нет доступных складов. Добавьте склад сначала.")
        return None, None

    console.print("Доступные склады:")
    for wh_id, wh_city in warehouses:
        console.print(f"  {wh_id}: {wh_city}")

    wh_id_input = prompt(
        "Введите ID склада или используйте Tab для выбора: ",
        validator=PositiveIntValidator(),
    ).strip()

    wh_id = int(wh_id_input)
    wh_city = None
    for w_id, w_city in warehouses:
        if w_id == wh_id:
            wh_city = w_city
            break

    if wh_city is None:
        render_error(f"Склад с ID {wh_id} не найден")
        return None, None

    return wh_id, wh_city


def get_products():
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT id, name, price FROM catalog.products ORDER BY name")
        return cur.fetchall()


def get_products_for_order(order_id: int):
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("""
            SELECT product_id FROM sales.order_items WHERE order_id = %s
        """, (order_id,))
        return [row[0] for row in cur.fetchall()]


def prompt_product(existing_product_ids: list[int] = None):
    products = get_products()
    if not products:
        render_error("Нет доступных товаров. Добавьте товар сначала.")
        return None, None, None

    if existing_product_ids is None:
        existing_product_ids = []

    available_products = [p for p in products if p[0] not in existing_product_ids]
    
    if not available_products:
        render_error("Все товары уже добавлены в заказ.")
        return None, None, None

    names = [p[1] for p in available_products]
    completer = WordCompleter(names, ignore_case=True, sentence=True)

    product_name = prompt(
        "Введите название товара или используйте Tab для автодополнения: ",
        completer=completer,
        validator=NonEmptyValidator(),
    ).strip()

    product = None
    for p_id, p_name, p_price in available_products:
        if p_name.lower() == product_name.lower():
            product = (p_id, p_name, p_price)
            break

    if product is None:
        render_error(f"Товар '{product_name}' не найден")
        return None, None, None

    return product[0], product[1], product[2]


def prompt_quantity():
    qty_str = prompt("Количество: ", validator=PositiveIntValidator()).strip()
    return int(qty_str)


def get_order_items(order_id: int):
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("""
            SELECT id, product_id, p.name, quantity, price
            FROM sales.order_items oi
            JOIN catalog.products p ON oi.product_id = p.id
            WHERE order_id = %s
            ORDER BY oi.id
        """, (order_id,))
        return cur.fetchall()


def select_order_item(order_id: int):
    items = get_order_items(order_id)
    if not items:
        render_error(f"В заказе #{order_id} нет позиций.")
        return None

    console.print("Доступные позиции заказа:")
    for item_id, _, product_name, quantity, price in items:
        console.print(f"  {item_id}: {product_name} x {quantity} ({price:.2f})")

    item_id_input = prompt(
        "Введите ID позиции или используйте Tab для выбора: ",
        validator=PositiveIntValidator(),
    ).strip()

    item_id = int(item_id_input)
    for i_id, _, _, _, _ in items:
        if i_id == item_id:
            return item_id

    render_error(f"Позиция с ID {item_id} не найдена")
    return None


def calculate_total_amount(order_id: int):
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("""
            SELECT SUM(quantity * price) FROM sales.order_items WHERE order_id = %s
        """, (order_id,))
        result = cur.fetchone()[0]
        return result if result else Decimal('0.00')


def update_order_total(order_id: int):
    conn = get_conn()
    total = calculate_total_amount(order_id)
    conn.execute("UPDATE sales.orders SET total_amount = %s WHERE id = %s", (total, order_id))


def is_order_published(order_id: int) -> bool:
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT status FROM sales.orders WHERE id = %s", (order_id,))
        row = cur.fetchone()
        if row:
            return row[0] != 'unpublished'
        return False


@command("list orders", "список всех заказов", CATEGORY_PRODUCTS, ["catalog_manager", "sales_manager"])
def list_orders() -> None:
    conn = get_conn()
    table = Table(title="Заказы", show_header=True, header_style="bold cyan")

    table.add_column("ID", style="dim", width=6, justify="right")
    table.add_column("Статус", style="cyan", min_width=15)
    table.add_column("Сумма", style="yellow", min_width=12)
    table.add_column("Дата создания", style="magenta", min_width=20)
    table.add_column("Склад", style="green", min_width=25)
    table.add_column("Создал", style="yellow", min_width=20)

    with conn.cursor() as cur:
        cur.execute("""
            SELECT o.id, o.status, o.total_amount, o.created_at, o.warehouse_id, w.city, u.username
            FROM sales.orders o
            JOIN catalog.warehouses w ON o.warehouse_id = w.id
            LEFT JOIN auth.users u ON o.created_by = u.id
            ORDER BY o.id
        """)
        rows = cur.fetchall()

    for row in rows:
        table.add_row(
            str(row[0]),
            row[1],
            f"{row[2]:.2f}",
            str(row[3]),
            f"{row[4]} ({row[5]})",
            row[6] or "N/A"
        )
    console.print(table)


@command("show order", "информация о заказе", CATEGORY_PRODUCTS, ["catalog_manager", "sales_manager"])
def show_order(_id: str) -> None:
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("""
            SELECT o.id, o.status, o.total_amount, o.created_at, o.warehouse_id, w.city, u.username
            FROM sales.orders o
            JOIN catalog.warehouses w ON o.warehouse_id = w.id
            LEFT JOIN auth.users u ON o.created_by = u.id
            WHERE o.id = %s
        """, (_id,))
        row = cur.fetchone()

    if row is None:
        render_error(f"Заказ с ID {_id} не найден")
        return

    order = Order(
        id=row[0],
        status=row[1],
        total_amount=row[2],
        created_at=str(row[3]),
        warehouse_id=row[4],
        warehouse_city=row[5],
        created_by_username=row[6]
    )
    _render_order(order)

    items = get_order_items(_id)
    if items:
        console.print("[bold cyan]Позиции заказа:[/bold cyan]")
        items_table = Table(show_header=True, header_style="bold cyan")
        items_table.add_column("ID", style="dim", width=6, justify="right")
        items_table.add_column("Товар", style="green", min_width=30)
        items_table.add_column("Количество", style="yellow", min_width=10)
        items_table.add_column("Цена", style="magenta", min_width=12)

        for item_id, product_id, product_name, quantity, price in items:
            items_table.add_row(str(item_id), product_name, str(quantity), f"{price:.2f}")
        console.print(items_table)


@command("add order", "добавить заказ (интерактивно)", CATEGORY_PRODUCTS, ["catalog_manager", "sales_manager"])
def add_order() -> None:
    from auth import auth_user
    user = auth_user()
    
    conn = get_conn()

    result = prompt_warehouse()
    if result[0] is None:
        return
    warehouse_id, _warehouse_city = result

    with conn.cursor() as cur:
        cur.execute(
            """INSERT INTO sales.orders (warehouse_id, created_by) VALUES (%s, %s)
            RETURNING id""",
            (warehouse_id, user.id),
        )
        result_row = cur.fetchone()
    order_id = result_row[0]

    console.print(f"[green]Заказ #{order_id} создан [/green]")

    add_more_items = True
    while add_more_items:
        existing_ids = get_products_for_order(order_id)
        product_result = prompt_product(existing_ids)
        
        if product_result[0] is None:
            if not existing_ids:
                render_error("Не удалось добавить товары. Попробуйте позже.")
                return
            break

        product_id, product_name, product_price = product_result
        quantity = prompt_quantity()

        item_price = Decimal(str(product_price))
        conn.execute(
            """INSERT INTO sales.order_items (order_id, product_id, quantity, price)
            VALUES (%s, %s, %s, %s)""",
            (order_id, product_id, quantity, item_price),
        )

        update_order_total(order_id)
        conn.commit()
        console.print(f"[green]Товар '{product_name}' добавлен в заказ #{order_id} [/green]")

        answer = prompt("Добавить еще товар? (y/n, д/н): ", validator=YesNoValidator())
        add_more_items = YesNoValidator.is_yes(answer)

    console.print(f"[green]Заказ #{order_id} успешно создан и заполнен [/green]")


@command("edit order", "редактировать заказ", CATEGORY_PRODUCTS, ["catalog_manager", "sales_manager"])
def edit_order(_id: str) -> None:
    if is_order_published(_id):
        render_error(f"Заказ #{_id} уже опубликован и не может быть отредактирован.")
        return

    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("""
            SELECT o.id, o.status, o.total_amount, o.created_at, o.warehouse_id, w.city, u.username
            FROM sales.orders o
            JOIN catalog.warehouses w ON o.warehouse_id = w.id
            LEFT JOIN auth.users u ON o.created_by = u.id
            WHERE o.id = %s
        """, (_id,))
        row = cur.fetchone()

    if row is None:
        render_error(f"Заказ с ID {_id} не найден")
        return

    order = Order(
        id=row[0],
        status=row[1],
        total_amount=row[2],
        created_at=str(row[3]),
        warehouse_id=row[4],
        warehouse_city=row[5],
        created_by_username=row[6]
    )
    _render_order(order)

    update_choice = prompt(
        "Хотите изменить склад? (y/n, д/н): ", validator=YesNoValidator()
    ).strip()

    if YesNoValidator.is_yes(update_choice):
        new_result = prompt_warehouse()
        if new_result[0] is None:
            return
        new_warehouse_id, _new_warehouse_city = new_result
        conn.execute(
            "UPDATE sales.orders SET warehouse_id = %s WHERE id = %s",
            (new_warehouse_id, _id),
        )
        console.print(f"[green]Склад заказа обновлен [/green]")

    update_order_total(_id)
    conn.commit()
    console.print(f"[green]Заказ #{_id} обновлен [/green]")


@command("delete order", "удалить заказ", CATEGORY_PRODUCTS)
def delete_order(_id: str) -> None:
    if is_order_published(_id):
        render_error(f"Заказ #{_id} уже опубликован и не может быть удален.")
        return

    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("""
            SELECT o.id, o.status, o.total_amount, o.created_at, o.warehouse_id, w.city, u.username
            FROM sales.orders o
            JOIN catalog.warehouses w ON o.warehouse_id = w.id
            LEFT JOIN auth.users u ON o.created_by = u.id
            WHERE o.id = %s
        """, (_id,))
        row = cur.fetchone()

    if row is None:
        render_error(f"Заказ с ID {_id} не найден")
        return

    order = Order(
        id=row[0],
        status=row[1],
        total_amount=row[2],
        created_at=str(row[3]),
        warehouse_id=row[4],
        warehouse_city=row[5],
        created_by_username=row[6]
    )
    _render_order(order)

    answer = prompt("Вы уверены? (y/n, д/н): ", validator=YesNoValidator())

    if YesNoValidator.is_yes(answer):
        conn.execute("DELETE FROM sales.orders WHERE id = %s", (_id,))
        conn.commit()
        console.print(f"[green]Заказ #{_id} удален [/green]")


@command("add order_item", "добавить позицию в заказ", CATEGORY_PRODUCTS)
def add_order_item(_id: str) -> None:
    if is_order_published(_id):
        render_error(f"Заказ #{_id} уже опубликован и не может быть отредактирован.")
        return

    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT id FROM sales.orders WHERE id = %s", (_id,))
        if cur.fetchone() is None:
            render_error(f"Заказ с ID {_id} не найден")
            return

    existing_ids = get_products_for_order(_id)
    product_result = prompt_product(existing_ids)

    if product_result[0] is None:
        return

    product_id, product_name, product_price = product_result
    quantity = prompt_quantity()

    item_price = Decimal(str(product_price))
    conn.execute(
        """INSERT INTO sales.order_items (order_id, product_id, quantity, price)
        VALUES (%s, %s, %s, %s)""",
        (_id, product_id, quantity, item_price),
    )

    update_order_total(_id)
    conn.commit()
    console.print(f"[green]Товар '{product_name}' добавлен в заказ #{_id} [/green]")


@command("edit order_item", "редактировать позицию заказа", CATEGORY_PRODUCTS)
def edit_order_item(_id: str) -> None:
    if is_order_published(_id):
        render_error(f"Заказ #{_id} уже опубликован и не может быть отредактирован.")
        return

    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT id FROM sales.orders WHERE id = %s", (_id,))
        if cur.fetchone() is None:
            render_error(f"Заказ с ID {_id} не найден")
            return

    item_id = select_order_item(_id)
    if item_id is None:
        return

    with conn.cursor() as cur:
        cur.execute("""
            SELECT oi.id, oi.product_id, p.name, oi.quantity, oi.price
            FROM sales.order_items oi
            JOIN catalog.products p ON oi.product_id = p.id
            WHERE oi.id = %s
        """, (item_id,))
        row = cur.fetchone()

    if row is None:
        render_error(f"Позиция с ID {item_id} не найдена")
        return

    item = OrderItem(
        id=row[0],
        order_id=_id,
        product_id=row[1],
        product_name=row[2],
        quantity=row[3],
        price=row[4]
    )
    _render_order_item(item)

    update_choice = prompt(
        "Хотите изменить товар? (y/n, д/н): ", validator=YesNoValidator()
    ).strip()

    if YesNoValidator.is_yes(update_choice):
        existing_ids = get_products_for_order(_id)
        existing_ids.remove(item.product_id)
        product_result = prompt_product(existing_ids)

        if product_result[0] is None:
            return

        new_product_id, new_product_name, new_product_price = product_result
        new_price = Decimal(str(new_product_price))
    else:
        new_product_id = item.product_id
        new_price = item.price

    new_quantity = prompt(
        "Количество: ", default=str(item.quantity), validator=PositiveIntValidator()
    ).strip()

    conn.execute(
        """UPDATE sales.order_items SET product_id = %s, quantity = %s, price = %s
        WHERE id = %s""",
        (new_product_id, int(new_quantity), new_price, item_id),
    )

    update_order_total(_id)
    conn.commit()
    console.print(f"[green]Позиция заказа #{item_id} обновлена [/green]")


@command("delete order_item", "удалить позицию заказа", CATEGORY_PRODUCTS)
def delete_order_item(_id: str) -> None:
    if is_order_published(_id):
        render_error(f"Заказ #{_id} уже опубликован и не может быть отредактирован.")
        return

    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT id FROM sales.orders WHERE id = %s", (_id,))
        if cur.fetchone() is None:
            render_error(f"Заказ с ID {_id} не найден")
            return

    item_id = select_order_item(_id)
    if item_id is None:
        return

    with conn.cursor() as cur:
        cur.execute("""
            SELECT oi.id, p.name
            FROM sales.order_items oi
            JOIN catalog.products p ON oi.product_id = p.id
            WHERE oi.id = %s
        """, (item_id,))
        row = cur.fetchone()

    if row is None:
        render_error(f"Позиция с ID {item_id} не найдена")
        return

    console.print(f"[bold cyan]Удаление позиции заказа #{item_id}:[/bold cyan]")
    console.print(f"  Товар: {row[1]}")

    answer = prompt("Вы уверены? (y/n, д/н): ", validator=YesNoValidator())

    if YesNoValidator.is_yes(answer):
        conn.execute("DELETE FROM sales.order_items WHERE id = %s", (item_id,))
        update_order_total(_id)
        conn.commit()
        console.print(f"[green]Позиция заказа #{item_id} удалена [/green]")


@command("publish order", "опубликовать заказ", CATEGORY_PRODUCTS)
def publish_order(_id: str) -> None:
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("""
            SELECT o.id, o.status FROM sales.orders o WHERE o.id = %s
        """, (_id,))
        row = cur.fetchone()

    if row is None:
        render_error(f"Заказ с ID {_id} не найден")
        return

    if row[1] != 'unpublished':
        render_error(f"Заказ #{_id} уже имеет статус '{row[1]}' и не может быть опубликован.")
        return

    conn.execute("UPDATE sales.orders SET status = 'new' WHERE id = %s", (_id,))
    conn.commit()
    console.print(f"[green]Заказ #{_id} опубликован и имеет статус 'new' [/green]")
