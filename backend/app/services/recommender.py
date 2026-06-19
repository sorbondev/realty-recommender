"""Рекомендательный движок.

Реализована item-based коллаборативная фильтрация на неявных откликах
(implicit feedback). Источник сигнала — история просмотров и избранное:
каждый факт взаимодействия пользователя с объектом формирует элемент
разрежённой матрицы «пользователь × объект».

Алгоритм:
  1. Построение матрицы взаимодействий R (m пользователей × n объектов).
  2. Расчёт матрицы похожести объектов S по косинусной мере между
     столбцами R (похожи объекты, которые смотрят одни и те же люди).
  3. Предсказание интереса пользователя u к объекту i:
         score(u, i) = Σ_j R[u, j] · S[i, j]
     по объектам j, с которыми пользователь уже взаимодействовал.
  4. Исключение уже просмотренных объектов и выдача top-K.

Косинусная мера выбрана как устойчивая к разной активности пользователей.
Для «холодного старта» (мало данных) предусмотрен content-based фолбэк по
схожести характеристик (цена, число комнат, тип, город).
"""
from typing import Optional

import numpy as np


class CollaborativeRecommender:
    def __init__(self, min_interactions: int = 2) -> None:
        self.min_interactions: int = min_interactions
        self.user_index: dict[int, int] = {}
        self.item_index: dict[int, int] = {}
        self.index_item: dict[int, int] = {}
        self.matrix: Optional[np.ndarray] = None
        self.similarity: Optional[np.ndarray] = None

    def fit(self, interactions: list[tuple[int, int, float]]) -> "CollaborativeRecommender":
        """Обучение на списке взаимодействий (user_id, property_id, weight)."""
        users: list[int] = sorted({u for u, _, _ in interactions})
        items: list[int] = sorted({i for _, i, _ in interactions})
        self.user_index = {u: k for k, u in enumerate(users)}
        self.item_index = {i: k for k, i in enumerate(items)}
        self.index_item = {k: i for i, k in self.item_index.items()}

        m: int = len(users)
        n: int = len(items)
        R: np.ndarray = np.zeros((m, n), dtype=float)
        for user_id, item_id, weight in interactions:
            row: int = self.user_index[user_id]
            col: int = self.item_index[item_id]
            R[row, col] += weight
        self.matrix = R

        # Косинусная похожесть между столбцами (объектами).
        norms: np.ndarray = np.linalg.norm(R, axis=0)
        norms[norms == 0] = 1e-9
        normalized: np.ndarray = R / norms
        self.similarity = normalized.T @ normalized
        np.fill_diagonal(self.similarity, 0.0)  # объект не похож «сам на себя»
        return self

    def recommend(self, user_id: int, top_k: int = 10,
                  exclude: Optional[set[int]] = None) -> list[tuple[int, float]]:
        """Top-K рекомендаций для пользователя: список (property_id, score)."""
        if exclude is None:
            exclude = set()
        if self.matrix is None or user_id not in self.user_index:
            return []

        u: int = self.user_index[user_id]
        user_vector: np.ndarray = self.matrix[u]            # отклики пользователя
        scores: np.ndarray = self.similarity @ user_vector  # предсказание по объектам

        seen: set[int] = {self.index_item[j] for j in np.nonzero(user_vector)[0]}
        ranked: list[tuple[int, float]] = []
        order: np.ndarray = np.argsort(scores)[::-1]
        for j in order:
            property_id: int = self.index_item[int(j)]
            if property_id in seen or property_id in exclude or scores[j] <= 0:
                continue
            ranked.append((property_id, float(round(scores[j], 4))))
            if len(ranked) >= top_k:
                break
        return ranked


def content_based_fallback(target, candidates,
                           top_k: int = 10) -> list[tuple[int, float]]:
    """Контентный фолбэк для холодного старта.

    Похожесть объектов оценивается по нормированным признакам: тип сделки,
    тип объекта, число комнат, близость цены. Возвращает (property_id, score).
    """
    results: list[tuple[int, float]] = []
    for candidate in candidates:
        if candidate.id == getattr(target, "id", None):
            continue
        score: float = 0.0
        if candidate.deal_type == target.deal_type:
            score += 0.3
        if candidate.property_type == target.property_type:
            score += 0.2
        if candidate.rooms == target.rooms:
            score += 0.2
        if target.price > 0:
            price_diff: float = abs(candidate.price - target.price) / target.price
            score += 0.3 * max(0.0, 1.0 - price_diff)
        results.append((candidate.id, round(score, 4)))
    results.sort(key=lambda pair: pair[1], reverse=True)
    return results[:top_k]
