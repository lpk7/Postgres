from dataclasses import dataclass
from decimal import Decimal

from prompt_toolkit import prompt
from rich.panel import Panel
from rich.table import Table

from console import console, render_error
from db import get_conn
from validators import (
    NonEmptyValidator,
    PriceValidator,
    YesNoValidator,
    PositiveIntValidator,
)
from commands import command, CATEGORY_PRODUCTS


@dataclass
class Product:
    id: int
    sku: str
    name: str
    price: Decimal
    category: str


def _render_product(product: Product) -> None:
    table = Table(show_header=False, box=None, padding=(0, 2))

    table.add_column("Поле", style="bold cyan", width=15)
    table.add_column("Значение", style="white")

    table.add_row("ID", str(product.id))
    table.add_row("SKU", product.sku)
    table.add_row("Название", product.name)
    table.add_row("Цена", f"{product.price:.2f}")
    table.add_row("Категория", product.category)

    panel = Panel(
        table,
        expand=False,
        title=f"[bold green]Товар #{product.id}[/bold green]",
        border_style="green",
    )

    console.print(panel)


def get_categories():
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT id, name FROM catalog.product_categories ORDER BY name")
        return cur.fetchall()


def prompt_category():
    categories = get_categories()
    if not categories:
        render_error("Нет доступных категорий. Добавьте категорию сначала.")
        return None, None

    console.print("Доступные категории:")
    for cat_id, cat_name in categories:
        console.print(f"  {cat_id}: {cat_name}")

    cat_id_input = prompt(
        "Введите ID категории или используйте Tab для выбора: ",
        validator=PositiveIntValidator(),
    ).strip()

    cat_id = int(cat_id_input)
    cat_name = None
    for c_id, c_name in categories:
        if c_id == cat_id:
            cat_name = c_name
            break

    if cat_name is None:
        render_error(f"Категория с ID {cat_id} не найдена")
        return None, None

    return cat_id, cat_name


@command("list products", "список всех товаров", CATEGORY_PRODUCTS, ["catalog_manager", "sales_manager"])
def list_products() -> None:
    conn = get_conn()
    table = Table(title="Товары", show_header=True, header_style="bold cyan")

    table.add_column("ID", style="dim", width=6, justify="right")
    table.add_column("SKU", style="cyan", min_width=15)
    table.add_column("Название", style="green", min_width=30)
    table.add_column("Цена", style="yellow", min_width=12)
    table.add_column("Категория", style="magenta", min_width=20)

    with conn.cursor() as cur:
        cur.execute("""
            SELECT p.id, p.sku, p.name, p.price, pc.name
            FROM catalog.products p
            JOIN catalog.product_categories pc ON p.product_category_id = pc.id
            ORDER BY p.id
        """)
        rows = cur.fetchall()

    for row in rows:
        table.add_row(str(row[0]), row[1], row[2], f"{row[3]:.2f}", row[4])
    console.print(table)


@command("show product", "информация о товаре", CATEGORY_PRODUCTS, ["catalog_manager", "sales_manager"])
def show_product(_id: str) -> None:
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT p.id, p.sku, p.name, p.price, pc.name
            FROM catalog.products p
            JOIN catalog.product_categories pc ON p.product_category_id = pc.id
            WHERE p.id = %s
        """,
            (_id,),
        )
        row = cur.fetchone()

    if row is None:
        render_error(f"Товар с ID {_id} не найден")
        return

    product = Product(id=row[0], sku=row[1], name=row[2], price=row[3], category=row[4])
    _render_product(product)


@command("add product", "добавить товар (интерактивно)", CATEGORY_PRODUCTS, ["catalog_manager"])
def add_product() -> None:
    conn = get_conn()

    sku = prompt("Артикул (SKU): ", validator=NonEmptyValidator()).strip()

    if len(sku) > 30:
        render_error("Артикул не должен превышать 30 символов")
        return

    name = prompt("Название товара: ", validator=NonEmptyValidator()).strip()
    price_str = prompt("Цена: ", validator=PriceValidator()).strip()
    price = float(price_str)

    result = prompt_category()
    if result[0] is None:
        return
    category_id, _category_name = result

    conn.execute(
        """INSERT INTO catalog.products (sku, name, price, product_category_id)
        VALUES (%s, %s, %s, %s)""",
        (sku, name, price, category_id),
    )
    console.print(f"[green]Товар '{name}' добавлен [/green]")


@command("edit product", "редактировать товар", CATEGORY_PRODUCTS, ["catalog_manager"])
def edit_product(_id: str) -> None:
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT p.id, p.sku, p.name, p.price, pc.name
            FROM catalog.products p
            JOIN catalog.product_categories pc ON p.product_category_id = pc.id
            WHERE p.id = %s
        """,
            (_id,),
        )
        row = cur.fetchone()

    if row is None:
        render_error(f"Товар с ID {_id} не найден")
        return

    product = Product(id=row[0], sku=row[1], name=row[2], price=row[3], category=row[4])
    _render_product(product)

    sku = prompt(
        "Артикул (SKU): ", default=product.sku, validator=NonEmptyValidator()
    ).strip()

    if len(sku) > 30:
        render_error("Артикул не должен превышать 30 символов")
        return

    name = prompt(
        "Название товара: ", default=product.name, validator=NonEmptyValidator()
    ).strip()
    price_str = prompt(
        "Цена: ", default=str(product.price), validator=PriceValidator()
    ).strip()
    price = float(price_str)

    result = prompt_category()
    if result[0] is None:
        return
    category_id, _category_name = result

    conn.execute(
        """UPDATE catalog.products SET sku = %s, name = %s, price = %s, product_category_id = %s
        WHERE id = %s""",
        (sku, name, price, category_id, _id),
    )
    console.print(f"[green]Товар '{name}' обновлен [/green]")


@command("delete product", "удалить товар", CATEGORY_PRODUCTS, ["catalog_manager"])
def delete_product(_id: str) -> None:
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT p.id, p.sku, p.name, p.price, pc.name
            FROM catalog.products p
            JOIN catalog.product_categories pc ON p.product_category_id = pc.id
            WHERE p.id = %s
        """,
            (_id,),
        )
        row = cur.fetchone()

    if row is None:
        render_error(f"Товар с ID {_id} не найден")
        return

    product = Product(id=row[0], sku=row[1], name=row[2], price=row[3], category=row[4])
    _render_product(product)

    answer = prompt("Вы уверены? (y/n, д/н): ", validator=YesNoValidator())

    if YesNoValidator.is_yes(answer):
        conn.execute("DELETE FROM catalog.products WHERE id = %s", (_id,))
        console.print(f"[green]Товар '{product.name}' удален [/green]")
