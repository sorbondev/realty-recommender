"""Тесты ядра рекомендательного движка (коллаборативная фильтрация)."""
from app.services.recommender import CollaborativeRecommender


def test_item_based_recommends_co_viewed_item():
    # Пользователи 1 и 2 смотрят объекты 10 и 20 → они похожи.
    # Пользователь 3 смотрел только 10 → ему должны порекомендовать 20.
    interactions = [
        (1, 10, 1.0), (1, 20, 1.0),
        (2, 10, 1.0), (2, 20, 1.0),
        (3, 10, 1.0),
    ]
    rec = CollaborativeRecommender().fit(interactions)
    result = rec.recommend(3, top_k=5)
    rec_ids = [pid for pid, _ in result]
    assert 20 in rec_ids
    assert 10 not in rec_ids  # уже просмотренное не рекомендуется


def test_unknown_user_returns_empty():
    rec = CollaborativeRecommender().fit([(1, 10, 1.0)])
    assert rec.recommend(999) == []


def test_scores_sorted_descending():
    interactions = [(1, 1, 1.0), (1, 2, 1.0), (2, 1, 1.0), (2, 2, 1.0),
                    (2, 3, 1.0), (3, 1, 1.0)]
    rec = CollaborativeRecommender().fit(interactions)
    result = rec.recommend(3, top_k=5)
    scores = [s for _, s in result]
    assert scores == sorted(scores, reverse=True)
