from django.db import models
from django.db.models import Q, UniqueConstraint


class AppUser(models.Model):
    name = models.CharField(max_length=50)
    password = models.CharField(max_length=50)

    class Meta:
        db_table = "users"

    def __str__(self) -> str:
        return self.name


class Good(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "active"
        DELETED = "deleted", "deleted"

    name = models.CharField(max_length=50)
    volume = models.IntegerField()
    weight = models.IntegerField()
    image_url = models.CharField(max_length=255, null=True, blank=True)
    status = models.CharField(max_length=50, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        db_table = "goods"

    def __str__(self) -> str:
        return self.name


class SpacexDelivery(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "draft"
        DELETED = "deleted", "deleted"
        FORMED = "formed", "formed"
        COMPLETED = "completed", "completed"
        REJECTED = "rejected", "rejected"

    creator = models.ForeignKey(AppUser, on_delete=models.PROTECT, related_name="deliveries_created")
    moderator = models.ForeignKey(
        AppUser, on_delete=models.PROTECT, related_name="deliveries_moderated", null=True, blank=True
    )

    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    formed_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    destination = models.CharField(max_length=255)

    rockets_needed = models.IntegerField(null=True, blank=True)

    class Meta:
        db_table = "spacex_delivery"
        constraints = [
            UniqueConstraint(
                fields=["creator"],
                condition=Q(status="draft"),
                name="uniq_spacex_delivery_one_draft_per_creator",
            )
        ]

    def __str__(self) -> str:
        return f"Delivery #{self.pk} ({self.status})"

    def calculate_rockets_needed(self) -> int:
        """
        Formula (demo): 1 rocket can carry 1000 kg total payload.
        rockets_needed = ceil(total_weight_kg / 1000)
        """
        total_weight = sum(i.good.weight * i.count for i in self.items.select_related("good").all())
        total_volume = sum(i.good.volume * i.count for i in self.items.select_related("good").all())
        rockets_by_weight = (total_weight + 999) // 1000
        rockets_by_volume = (total_volume + 99) // 100
        return max(rockets_by_weight, rockets_by_volume)


class SpacexDeliveryCalculated(models.Model):
    request = models.ForeignKey(SpacexDelivery, on_delete=models.PROTECT, related_name="items")
    good = models.ForeignKey(Good, on_delete=models.PROTECT, related_name="request_items")

    count = models.IntegerField(default=1)

    class Meta:
        db_table = "spacex_delivery_calculated"
        constraints = [
            UniqueConstraint(fields=["request", "good"], name="uniq_spacex_delivery_good"),
        ]

    def __str__(self) -> str:
        return f"{self.request_id} x {self.good_id} ({self.count})"

# Create your models here.
