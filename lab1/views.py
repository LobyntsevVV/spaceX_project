from django.db import connection, transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import AppUser, Good, SpacexDelivery, SpacexDeliveryCalculated

TRASHBOX_DATA = {"file_url": "http://localhost:9000/lab1/trashbox.png"}
SEARCH_DATA = {"file_url": "http://localhost:9000/lab1/search.png"}


def _get_demo_user() -> AppUser:
    user = AppUser.objects.order_by("id").first()
    if user:
        return user
    return AppUser.objects.create(name="demo", password="demo")


def _get_draft_request(user: AppUser) -> SpacexDelivery | None:
    return (
        SpacexDelivery.objects.filter(creator=user, status=SpacexDelivery.Status.DRAFT)
        .prefetch_related("items__good")
        .first()
    )


def get_goods(request):
    user = _get_demo_user()
    q = (request.GET.get("q") or "").strip()

    goods_qs = Good.objects.filter(status=Good.Status.ACTIVE).order_by("id")
    if q:
        goods_qs = goods_qs.filter(name__icontains=q)

    draft = _get_draft_request(user)
    cart_count = 0
    if draft:
        cart_count = sum(i.count for i in draft.items.all())

    goods = [
        {
            "id": g.id,
            "title": g.name,
            "file_url": g.image_url or "",
            "weight": g.weight,
            "volume": g.volume,
        }
        for g in goods_qs
    ]

    return render(
        request,
        "orders.html",
        {
            "data": {
                "orders": goods,
                "trashbox": {**TRASHBOX_DATA, "count": cart_count, "active": bool(draft), "request_id": getattr(draft, "id", None)},
                "search": SEARCH_DATA,
            }
        },
    )


def get_good(request, id: int):
    g = get_object_or_404(Good, pk=id, status=Good.Status.ACTIVE)
    good = {
        "id": g.id,
        "title": g.name,
        "file_url": g.image_url or "",
        "weight": g.weight,
        "volume": g.volume,
    }
    return render(request, "good.html", {"data": {"good": good, "id": id}})


def add_to_cart(request, good_id: int):
    if request.method != "POST":
        raise Http404()

    user = _get_demo_user()
    good = get_object_or_404(Good, pk=good_id, status=Good.Status.ACTIVE)

    with transaction.atomic():
        draft = _get_draft_request(user)
        if not draft:
            draft = SpacexDelivery.objects.create(
                creator=user,
                status=SpacexDelivery.Status.DRAFT,
                destination="до северной станции",
                formed_at=None,
                completed_at=None,
            )

        item, created = SpacexDeliveryCalculated.objects.get_or_create(request=draft, good=good, defaults={"count": 1})
        if not created:
            item.count = item.count + 1
            item.save(update_fields=["count"])

    return redirect("orders")


def get_request(request, id: int):
    user = _get_demo_user()
    delivery = get_object_or_404(SpacexDelivery, pk=id, creator=user)
    if delivery.status == SpacexDelivery.Status.DELETED:
        raise Http404()

    items = delivery.items.select_related("good").order_by("position", "id")
    orders = [
        {
            "title": i.good.name,
            "file_url": i.good.image_url or "",
            "weight": i.good.weight,
            "volume": i.good.volume,
            "count": i.count,
        }
        for i in items
    ]

    total_weight = sum(i["weight"] * i["count"] for i in orders)
    total_volume = sum(i["volume"] * i["count"] for i in orders)

    if delivery.rockets_needed is not None:
        rockets_needed = delivery.rockets_needed
    else:
        rockets_by_weight = (total_weight + 999) // 1000
        rockets_by_volume = (total_volume + 99) // 100
        rockets_needed = max(rockets_by_weight, rockets_by_volume)

    context = {
        "orders": orders,
        "date": delivery.created_at.date(),
        "id": delivery.id,
        "count": rockets_needed,
        "description": delivery.destination,
        "formula": "rockets_needed = ceil(total_weight_kg / 1000)",
        "total_weight": total_weight,
    }
    return render(request, "spacex_delivery_request.html", context)


def delete_request(request, request_id: int):
    if request.method != "POST":
        raise Http404()

    user = _get_demo_user()

    with connection.cursor() as cursor:
        cursor.execute(
            """
            UPDATE spacex_delivery
            SET status = %s, formed_at = COALESCE(formed_at, %s)
            WHERE id = %s AND creator_id = %s AND status <> %s
            """,
            [
                SpacexDelivery.Status.DELETED,
                timezone.now(),
                request_id,
                user.id,
                SpacexDelivery.Status.DELETED,
            ],
        )

    return redirect("orders")