from rest_framework import serializers
from .models import Good, SpacexDelivery, SpacexDeliveryCalculated, AppUser
from .authentication import get_demo_user
from django.utils import timezone
from .minio_utils import upload_file


# --- Good ---
class GoodListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Good
        fields = ['id', 'name', 'volume', 'weight', 'image_url']

class GoodDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Good
        fields = '__all__'

class GoodCreateSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(required=False, write_only=True)

    class Meta:
        model = Good
        fields = ['name', 'volume', 'weight', 'image']

    def create(self, validated_data):
        image = validated_data.pop('image', None)
        good = Good.objects.create(**validated_data, status=Good.Status.ACTIVE)

        if image:
            good.image_url = upload_file(image, 'images')

        good.save()
        return good

# --- SpacexDeliveryCalculated (позиции заявки) ---
class CartItemSerializer(serializers.ModelSerializer):
    # Пишем id товара вместо pk промежуточной записи
    id = serializers.IntegerField(source='good.id', read_only=True)
    good_name = serializers.CharField(source='good.name', read_only=True)
    good_image = serializers.CharField(source='good.image_url', read_only=True)
    weight = serializers.IntegerField(source='good.weight', read_only=True)
    volume = serializers.IntegerField(source='good.volume', read_only=True)
    count = serializers.IntegerField(default=1)

    # Поле good_id остаётся write_only для операций добавления/обновления
    good_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = SpacexDeliveryCalculated
        fields = ['id', 'good_name', 'good_image', 'weight', 'volume', 'count', 'good_id']

# --- SpacexDelivery ---
class RequestListSerializer(serializers.ModelSerializer):
    creator_name = serializers.CharField(source='creator.name', read_only=True)
    moderator_name = serializers.CharField(source='moderator.name', read_only=True)
    items_count = serializers.SerializerMethodField()
    rockets_needed = serializers.IntegerField(read_only=True)

    class Meta:
        model = SpacexDelivery
        fields = [
            'id', 'status', 'created_at', 'formed_at', 'completed_at',
            'destination', 'rockets_needed',
            'creator_name', 'moderator_name', 'items_count'
        ]

    def get_items_count(self, obj):
        return obj.items.count()

class RequestDetailSerializer(serializers.ModelSerializer):
    creator_name = serializers.CharField(source='creator.name', read_only=True)
    moderator_name = serializers.CharField(source='moderator.name', read_only=True)
    items = CartItemSerializer(many=True, read_only=True)
    rockets_needed = serializers.IntegerField(read_only=True)

    class Meta:
        model = SpacexDelivery
        fields = [
            'id', 'status', 'created_at', 'formed_at', 'completed_at',
            'destination', 'rockets_needed',
            'creator_name', 'moderator_name', 'items'
        ]

class RequestUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = SpacexDelivery
        fields = ['destination']

class FormRequestSerializer(serializers.Serializer):
    pass

class ModerateRequestSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=['complete', 'reject'])

class RegisterUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = AppUser
        fields = ['name', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        return AppUser.objects.create(**validated_data)