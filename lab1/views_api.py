from rest_framework import viewsets, status, permissions, generics, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import filters
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db import transaction
from django.db import models
from django_filters.rest_framework import DjangoFilterBackend, FilterSet, DateFilter, CharFilter

from .models import Good, SpacexDelivery, SpacexDeliveryCalculated
from .serializers import (
    GoodListSerializer, GoodDetailSerializer, GoodCreateSerializer,
    CartItemSerializer, RequestListSerializer, RequestDetailSerializer,
    RequestUpdateSerializer, FormRequestSerializer, ModerateRequestSerializer,
    RegisterUserSerializer
)
from .authentication import get_demo_user
from .permissions import IsCreator, IsModerator

# Фильтры для заявок
class RequestFilter(FilterSet):
    formed_after = DateFilter(field_name='formed_at', lookup_expr='gte')
    formed_before = DateFilter(field_name='formed_at', lookup_expr='lte')
    status = CharFilter(field_name='status')

    class Meta:
        model = SpacexDelivery
        fields = ['formed_after', 'formed_before', 'status']


# 1. Товары
class GoodViewSet(viewsets.ModelViewSet):
    queryset = Good.objects.filter(status=Good.Status.ACTIVE)
    permission_classes = [permissions.AllowAny]  # список и детали доступны всем, создание - демо
    filter_backends = [filters.SearchFilter]      
    search_fields = ['name']                      

    def get_serializer_class(self):
        if self.action == 'list':
            return GoodListSerializer
        elif self.action == 'retrieve':
            return GoodDetailSerializer
        elif self.action == 'create':
            return GoodCreateSerializer
        return GoodDetailSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [IsCreator()]
        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save()


# 2. Корзина и позиции
class CartViewSet(viewsets.ViewSet):
    permission_classes = [IsCreator]

    def get_draft(self):
        user = get_demo_user()
        return SpacexDelivery.objects.filter(
            creator=user, status=SpacexDelivery.Status.DRAFT
        ).first()

    # GET /api/cart/ – иконка корзины
    def list(self, request):
        draft = self.get_draft()
        if not draft:
            return Response({'request_id': None, 'count': 0})
        count = draft.items.aggregate(total=models.Sum('count'))['total'] or 0
        return Response({'request_id': draft.id, 'count': count})

    # POST /api/cart/items/ – добавить товар
    @action(detail=False, methods=['post'], url_path='items')
    def add_item(self, request):
        good_id = request.data.get('good_id')
        count = int(request.data.get('count', 1))
        good = get_object_or_404(Good, id=good_id, status=Good.Status.ACTIVE)
        user = get_demo_user()

        with transaction.atomic():
            draft = self.get_draft()
            if not draft:
                draft = SpacexDelivery.objects.create(
                    creator=user,
                    status=SpacexDelivery.Status.DRAFT,
                    destination='',
                    formed_at=None,
                    completed_at=None
                )
            item, created = SpacexDeliveryCalculated.objects.get_or_create(
                request=draft, good=good, defaults={'count': count}
            )
            if not created:
                item.count += count
                item.save()
        serializer = CartItemSerializer(item)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    # PUT /api/cart/items/{good_id}/ – обновить количество
    @action(detail=False, methods=['put'], url_path='items/<str:good_id>')
    def update_item(self, request, good_id=None):
        draft = self.get_draft()
        if not draft:
            return Response({'error': 'Нет черновика'}, status=status.HTTP_404_NOT_FOUND)
        item = get_object_or_404(SpacexDeliveryCalculated, request=draft, good_id=good_id)
        new_count = request.data.get('count')
        if new_count is not None:
            item.count = int(new_count)
            item.save()
        serializer = CartItemSerializer(item)
        return Response(serializer.data)

    # DELETE /api/cart/items/{good_id}/ – удалить позицию
    @action(detail=False, methods=['delete'], url_path='items/(?P<good_id>[^/.]+)')
    def remove_item(self, request, good_id=None):
        draft = self.get_draft()
        if not draft:
            return Response({'error': 'Нет черновика'}, status=status.HTTP_404_NOT_FOUND)
        item = get_object_or_404(SpacexDeliveryCalculated, request=draft, good_id=good_id)
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# 3. Заявки
class RequestViewSet(viewsets.ModelViewSet):
    serializer_class = RequestListSerializer
    permission_classes = [IsCreator]
    filter_backends = [DjangoFilterBackend]
    filterset_class = RequestFilter

    def get_queryset(self):
        # База: исключаем только удалённые
        qs = SpacexDelivery.objects.exclude(status=SpacexDelivery.Status.DELETED)
        # Для списка дополнительно исключаем черновики
        if self.action == 'list':
            qs = qs.exclude(status=SpacexDelivery.Status.DRAFT)
        return qs.select_related('creator', 'moderator').prefetch_related('items')

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return RequestDetailSerializer
        if self.action in ['update', 'partial_update']:
            return RequestUpdateSerializer
        return RequestListSerializer

    def get_object(self):
        obj = super().get_object()
        # Дополнительная проверка: если каким-то образом попали сюда, но статус deleted — 404
        if obj.status == SpacexDelivery.Status.DELETED:
            raise Http404
        return obj

    # PUT изменения темы (только создатель и только черновик)
    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.status != SpacexDelivery.Status.DRAFT:
            return Response({'error': 'Можно редактировать только черновик'}, status=status.HTTP_400_BAD_REQUEST)
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    # DELETE (удаление заявки создателем)
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.status == SpacexDelivery.Status.DELETED:
            return Response({'error': 'Уже удалена'}, status=status.HTTP_400_BAD_REQUEST)
        # Устанавливаем статус deleted, сохраняем formed_at если не было
        instance.status = SpacexDelivery.Status.DELETED
        if not instance.formed_at:
            instance.formed_at = timezone.now()
        instance.save()
        return Response(status=status.HTTP_204_NO_CONTENT)

    # POST .../form/ – сформировать
    @action(detail=True, methods=['post'], permission_classes=[IsCreator])
    def form(self, request, pk=None):
        instance = self.get_object()
        if instance.status != SpacexDelivery.Status.DRAFT:
            return Response({'error': 'Только черновик можно сформировать'}, status=status.HTTP_400_BAD_REQUEST)
        # Проверка обязательных полей
        if not instance.destination:
            return Response({'error': 'Не указано место назначения'}, status=status.HTTP_400_BAD_REQUEST)
        if not instance.items.exists():
            return Response({'error': 'Заявка пуста'}, status=status.HTTP_400_BAD_REQUEST)
        # Вычисляем и сохраняем rockets_needed
        instance.rockets_needed = instance.calculate_rockets_needed()
        instance.status = SpacexDelivery.Status.FORMED
        instance.formed_at = timezone.now()
        instance.save()
        return Response({'status': 'formed', 'rockets_needed': instance.rockets_needed})

    # POST .../moderate/ – завершить/отклонить
    @action(detail=True, methods=['post'], permission_classes=[IsModerator])
    def moderate(self, request, pk=None):
        instance = self.get_object()
        if instance.status != SpacexDelivery.Status.FORMED:
            return Response({'error': 'Можно обработать только сформированную заявку'}, status=status.HTTP_400_BAD_REQUEST)
        serializer = ModerateRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        action = serializer.validated_data['action']
        user = get_demo_user()
        if action == 'complete':
            instance.status = SpacexDelivery.Status.COMPLETED
        else:
            instance.status = SpacexDelivery.Status.REJECTED
        instance.moderator = user
        instance.completed_at = timezone.now()
        instance.save()
        return Response({'status': instance.status})


# 4. Регистрация пользователя
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterUserSerializer
    permission_classes = [permissions.AllowAny]