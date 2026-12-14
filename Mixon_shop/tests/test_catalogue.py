import pytest


@pytest.mark.django_db
def test_catalogue_paginates_at_twelve_per_page(client, make_product):
    products = [make_product(name=f"Product {i}") for i in range(15)]

    response = client.get("/catalogue/")
    assert response.status_code == 200
    text = response.content.decode()
    shown = sum(1 for p in products if f"/product/{p.id}/" in text)
    assert shown == 12

    response = client.get("/catalogue/?page=2")
    text = response.content.decode()
    shown = sum(1 for p in products if f"/product/{p.id}/" in text)
    assert shown == 3


@pytest.mark.django_db
@pytest.mark.parametrize("category_id", ["not-a-number", "999999"])
def test_garbage_or_missing_category_id_does_not_crash(client, category_id):
    """Регрессия: голый except: вокруг Category.objects.get(id=...) —
    теперь ловит конкретно DoesNotExist/ValueError/TypeError."""
    response = client.get(f"/catalogue/?product_category_id={category_id}")
    assert response.status_code == 200


@pytest.mark.django_db
def test_search_finds_product_by_name(client, make_product):
    make_product(name="Шпатлевка Уникальная")
    make_product(name="Грунт Универсальный")

    response = client.get("/search/?query=Шпатлевка")
    assert response.status_code == 200
    text = response.content.decode()
    assert "Шпатлевка Уникальная" in text
    assert "Грунт Универсальный" not in text


@pytest.mark.django_db
def test_category_shows_its_products_even_without_linked_type(client, category, make_product):
    """Регрессия (правки 03-11-2026): при выборе группы в меню каталог был пуст,
    потому что фильтр шёл через типы, связанные с категорией, а не через
    категорию самого товара."""
    from Mixon_shop.models import Category, ProductType

    other = Category.objects.create(name="Other")
    loose_type = ProductType.objects.create(name="Loose")  # не связан ни с одной категорией
    in_cat = make_product(name="In category", type=loose_type)
    no_type = make_product(name="No type", type=None)
    elsewhere = make_product(name="Elsewhere")
    elsewhere.category = other
    elsewhere.save()

    text = client.get(f"/catalogue/?product_category_id={category.id}").content.decode()
    assert f"/product/{in_cat.id}/" in text
    assert f"/product/{no_type.id}/" in text
    assert f"/product/{elsewhere.id}/" not in text
    # тип товара из этой категории попадает в фильтр «Вид»
    assert f'value="{loose_type.id}"' in text


@pytest.mark.django_db
def test_catalogue_without_category_shows_products_without_type(client, make_product):
    product = make_product(name="No type", type=None)
    text = client.get("/catalogue/").content.decode()
    assert f"/product/{product.id}/" in text


@pytest.mark.django_db
def test_catalogue_has_column_switch(client):
    text = client.get("/catalogue/").content.decode()
    assert 'data-columns="4"' in text and 'data-columns="3"' in text
    assert "products-grid--4" in text
