"""
ViewSet'ы для раскидок, комментариев, рейтингов, избранного.

ViewSet — класс, который обрабатывает HTTP запросы.
ModelViewSet автоматически создаёт CRUD endpoints.
"""

from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum

from .models import Lineup, LineupRating, Comment, Favorite
from .serializers import (
    LineupListSerializer,
    LineupDetailSerializer,
    LineupCreateSerializer,
    CommentSerializer,
    LineupRatingSerializer,
    FavoriteSerializer,
)


class LineupViewSet(viewsets.ModelViewSet):
    """
    ViewSet для раскидок.

    Endpoints:
    - GET /api/v1/lineups/          → список раскидок
    - GET /api/v1/lineups/{id}/     → одна раскидка
    - POST /api/v1/lineups/         → создать раскидку
    - PUT /api/v1/lineups/{id}/     → обновить раскидку
    - DELETE /api/v1/lineups/{id}/  → удалить раскидку
    - GET /api/v1/lineups/popular/  → популярные
    - GET /api/v1/lineups/recent/   → последние
    """

    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]

    # Фильтры: ?map=<id>&grenade_type=<id>&side=t&difficulty=easy
    filterset_fields = ['map', 'grenade_type', 'side', 'difficulty']

    # Поиск: ?search=smoke
    search_fields = ['title', 'description', 'tags']

    # Сортировка: ?ordering=-created_at (новые), ?ordering=-rating (по рейтингу)
    ordering_fields = ['created_at', 'views_count']
    ordering = ['-created_at']  # По умолчанию — новые сверху

    def get_serializer_class(self):
        """
        Возвращаем РАЗНЫЕ serializer'ы для разных действий.

        list → короткий (для карточек)
        retrieve → полный (для детальной страницы)
        create → для создания
        """
        if self.action == 'list':
            return LineupListSerializer
        elif self.action == 'retrieve':
            return LineupDetailSerializer
        elif self.action == 'create':
            return LineupCreateSerializer
        return LineupListSerializer

    def get_queryset(self):
        """
        Возвращаем QuerySet раскидок.

        Если НЕ админ — только одобренные раскидки.
        Если админ — все (включая на модерации).
        """
        user = self.request.user

        if user.is_authenticated and user.is_staff:
            return Lineup.objects.select_related('map', 'grenade_type', 'author').all()

        # Обычным пользователям — только одобренные
        return Lineup.objects.select_related('map', 'grenade_type', 'author').filter(
            is_approved=True
        )

    def retrieve(self, request, *args, **kwargs):
        """
        Переопределяем GET одной раскидки.

        Увеличиваем счётчик просмотров.
        """
        instance = self.get_object()
        instance.increment_views()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def popular(self, request):
        """
        GET /api/v1/lineups/popular/

        Возвращаем самые популярные раскидки (по рейтингу).
        """
        queryset = self.get_queryset().annotate(
            total_rating=Sum('ratings__vote')
        ).order_by('-total_rating', '-views_count')[:20]

        serializer = LineupListSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def recent(self, request):
        """
        GET /api/v1/lineups/recent/

        Возвращаем последние раскидки.
        """
        queryset = self.get_queryset()[:20]
        serializer = LineupListSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def rate(self, request, pk=None):
        """
        POST /api/v1/lineups/{id}/rate/

        Проголосовать за раскидку (+1 или -1).

        Тело запроса:
        {
            "vote": 1  или  -1
        }
        """
        lineup = self.get_object()
        user = request.user

        if not user.is_authenticated:
            return Response(
                {'detail': 'Нужно авторизоваться'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        vote = request.data.get('vote')

        # Проверяем, что vote = +1 или -1
        if vote not in [1, -1]:
            return Response(
                {'detail': 'vote должен быть +1 или -1'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Создаём или обновляем рейтинг
        rating, created = LineupRating.objects.update_or_create(
            lineup=lineup,
            user=user,
            defaults={'vote': vote},
        )

        serializer = LineupRatingSerializer(rating)
        status_code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
        return Response(serializer.data, status=status_code)

    @action(detail=True, methods=['get'])
    def rating(self, request, pk=None):
        """
        GET /api/v1/lineups/{id}/rating/

        Получить рейтинг раскидки и голос пользователя.
        """
        lineup = self.get_object()

        total_rating = lineup.get_rating()

        user_vote = None
        if request.user.is_authenticated:
            user_rating = LineupRating.objects.filter(
                lineup=lineup, user=request.user
            ).first()
            if user_rating:
                user_vote = user_rating.vote

        return Response({
            'total_rating': total_rating,
            'user_vote': user_vote,
        })

    @action(detail=True, methods=['post'])
    def favorite(self, request, pk=None):
        """
        POST /api/v1/lineups/{id}/favorite/

        Добавить в избранное.
        """
        lineup = self.get_object()
        user = request.user

        if not user.is_authenticated:
            return Response(
                {'detail': 'Нужно авторизоваться'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        favorite, created = Favorite.objects.get_or_create(
            user=user,
            lineup=lineup,
        )

        if created:
            return Response({'detail': 'Добавлено в избранное'}, status=status.HTTP_201_CREATED)
        return Response({'detail': 'Уже в избранном'}, status=status.HTTP_400_BAD_REQUEST)

    @favorite.mapping.delete
    def unfavorite(self, request, pk=None):
        """
        DELETE /api/v1/lineups/{id}/favorite/

        Убрать из избранного.
        """
        lineup = self.get_object()
        user = request.user

        if not user.is_authenticated:
            return Response(
                {'detail': 'Нужно авторизоваться'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        deleted, _ = Favorite.objects.filter(user=user, lineup=lineup).delete()

        if deleted:
            return Response({'detail': 'Убрано из избранного'}, status=status.HTTP_200_OK)
        return Response({'detail': 'Не найдено в избранном'}, status=status.HTTP_404_NOT_FOUND)


class CommentViewSet(viewsets.ModelViewSet):
    """
    ViewSet для комментариев.

    Endpoints:
    - GET /api/v1/lineups/{lineup_id}/comments/  → список комментариев
    - POST /api/v1/lineups/{lineup_id}/comments/ → добавить комментарий
    """

    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        """Комментарии к конкретной раскидке."""
        lineup_id = self.kwargs.get('lineup_pk')
        return Comment.objects.filter(
            lineup_id=lineup_id
        ).select_related('user').order_by('created_at')

    def perform_create(self, serializer):
        """При создании добавляем lineup_id и user из request."""
        lineup_id = self.kwargs.get('lineup_pk')
        serializer.save(lineup_id=lineup_id, user=self.request.user)


class FavoriteViewSet(viewsets.ModelViewSet):
    """
    ViewSet для избранного пользователя.

    GET /api/v1/users/me/favorites/ — список избранного
    """

    serializer_class = FavoriteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Favorite.objects.filter(
            user=self.request.user
        ).select_related('lineup').order_by('-created_at')
