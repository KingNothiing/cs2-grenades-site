"""
Полное тестирование всех API endpoints.
Запуск: python test_full_api.py
"""
import requests
import json

BASE = "http://localhost:8000/api/v1"

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BOLD = "\033[1m"
RESET = "\033[0m"

passed = 0
failed = 0


def test(num, name, condition, detail=""):
    global passed, failed
    status = f"{GREEN}✅ PASS{RESET}" if condition else f"{RED}❌ FAIL{RESET}"
    print(f"  Тест {num}: {name} → {status}")
    if detail and not condition:
        print(f"    {detail}")
    if condition:
        passed += 1
    else:
        failed += 1


def main():
    global passed, failed
    s = requests.Session()

    print(f"\n{BOLD}{'=' * 60}")
    print(f"🧪 ПОЛНОЕ ТЕСТИРОВАНИЕ API — CS2 Grenades Site")
    print(f"{'=' * 60}\n")

    # ─── ANONYMOUS ENDPOINTS ───
    print(f"{BOLD}── Анонимные запросы ──{RESET}")

    r = s.get(f"{BASE}/maps/")
    test(1, "GET /maps/ пустой", r.status_code == 200 and r.json()["count"] == 0,
         r.text[:100])

    r = s.get(f"{BASE}/grenade-types/")
    test(2, "GET /grenade-types/ пустой", r.status_code == 200 and r.json()["count"] == 0,
         r.text[:100])

    r = s.get(f"{BASE}/lineups/")
    test(3, "GET /lineups/ пустой", r.status_code == 200 and r.json()["count"] == 0)

    r = s.get(f"{BASE}/lineups/popular/")
    test(4, "GET /lineups/popular/", r.status_code == 200)

    r = s.get(f"{BASE}/lineups/recent/")
    test(5, "GET /lineups/recent/", r.status_code == 200)

    # ─── AUTH ───
    print(f"\n{BOLD}── Авторизация ──{RESET}")

    r = s.post(f"{BASE}/auth/users/", json={
        "username": "aloha", "email": "aloha@cs.com", "password": "strongpass123"
    })
    test(6, "Регистрация", r.status_code == 201,
         str(r.json())[:100] if r.status_code != 201 else "")

    r = s.post(f"{BASE}/auth/jwt/create/", json={
        "email": "aloha@cs.com", "password": "strongpass123"
    })
    test(7, "Логин → токен", r.status_code == 200 and "access" in r.json(),
         str(r.json())[:80] if r.status_code != 200 else "")

    token = r.json()["access"]
    s.headers.update({"Authorization": f"Bearer {token}"})

    r = s.get(f"{BASE}/auth/users/me/")
    test(8, "GET /auth/users/me/", r.status_code == 200 and r.json()["username"] == "aloha")

    # ─── CREATE DATA ───
    print(f"\n{BOLD}── Создание данных ──{RESET}")

    r = s.post(f"{BASE}/maps/", json={
        "name": "mirage", "display_name": "Mirage", "is_active": True
    })
    test(9, "POST /maps/ — Mirage", r.status_code == 201)
    map_id = r.json()["id"]

    r = s.post(f"{BASE}/maps/", json={
        "name": "inferno", "display_name": "Inferno", "is_active": True
    })
    test(10, "POST /maps/ — Inferno", r.status_code == 201)
    map_id2 = r.json()["id"]

    r = s.post(f"{BASE}/grenade-types/", json={
        "name": "smoke", "display_name": "Smoke"
    })
    test(11, "POST /grenade-types/ — smoke", r.status_code == 201)
    gt_smoke = r.json()["id"]

    r = s.post(f"{BASE}/grenade-types/", json={
        "name": "flash", "display_name": "Flashbang"
    })
    test(12, "POST /grenade-types/ — flash", r.status_code == 201)
    gt_flash = r.json()["id"]

    # ─── LINEUPS CRUD ───
    print(f"\n{BOLD}── Раскидки (CRUD) ──{RESET}")

    r = s.post(f"{BASE}/lineups/", json={
        "map": map_id, "grenade_type": gt_smoke,
        "title": "Smoke A-site from CT",
        "description": "Стандартная раскидка",
        "side": "t", "difficulty": "easy",
        "video_url": "https://youtube.com/watch?v=aaa",
        "tags": "a-site,execute"
    })
    test(13, "POST /lineups/ — smoke A", r.status_code == 201)
    lineup1_id = r.json()["id"]

    r = s.post(f"{BASE}/lineups/", json={
        "map": map_id, "grenade_type": gt_smoke,
        "title": "Smoke B-site from T spawn",
        "side": "t", "difficulty": "medium",
        "video_url": "https://youtube.com/watch?v=bbb",
        "tags": "b-site"
    })
    test(14, "POST /lineups/ — smoke B", r.status_code == 201)
    lineup2_id = r.json()["id"]

    r = s.post(f"{BASE}/lineups/", json={
        "map": map_id2, "grenade_type": gt_flash,
        "title": "Flash Banana on Inferno",
        "side": "t", "difficulty": "hard",
        "video_url": "https://youtube.com/watch?v=ccc",
        "tags": "b-site,execute"
    })
    test(15, "POST /lineups/ — flash Inferno", r.status_code == 201)
    lineup3_id = r.json()["id"]

    # ─── READ ───
    print(f"\n{BOLD}── Чтение ──{RESET}")

    r = s.get(f"{BASE}/lineups/")
    data = r.json()
    test(16, "GET /lineups/ — count=3", data["count"] == 3,
         f"count={data['count']}")

    r = s.get(f"{BASE}/lineups/{lineup1_id}/")
    test(17, "GET /lineups/{id}/ — detail",
         r.status_code == 200 and r.json()["title"] == "Smoke A-site from CT")
    test(18, "  views_count=1", r.json().get("views_count") == 1)

    # Второй запрос — views должен вырасти
    r = s.get(f"{BASE}/lineups/{lineup1_id}/")
    test(19, "  views_count=2 (повторный запрос)", r.json().get("views_count") == 2)

    # ─── FILTERING ───
    print(f"\n{BOLD}── Фильтрация ──{RESET}")

    r = s.get(f"{BASE}/lineups/", params={"map": map_id})
    test(20, "Фильтр по map", r.json()["count"] == 2)

    r = s.get(f"{BASE}/lineups/", params={"side": "t"})
    test(21, "Фильтр по side", r.json()["count"] == 3)

    r = s.get(f"{BASE}/lineups/", params={"difficulty": "easy"})
    test(22, "Фильтр по difficulty", r.json()["count"] == 1)

    r = s.get(f"{BASE}/lineups/", params={"search": "Banana"})
    test(23, "Поиск по title", r.json()["count"] == 1)

    # ─── RATINGS ───
    print(f"\n{BOLD}── Рейтинги ──{RESET}")

    r = s.post(f"{BASE}/lineups/{lineup1_id}/rate/", json={"vote": 1})
    test(24, "POST rate +1", r.status_code in [200, 201])

    r = s.post(f"{BASE}/lineups/{lineup1_id}/rate/", json={"vote": -1})
    test(25, "POST rate -1 (change)", r.status_code in [200, 201] and r.json()["vote"] == -1)

    r = s.get(f"{BASE}/lineups/{lineup1_id}/rating/")
    test(26, "GET rating", r.json()["total_rating"] == -1 and r.json()["user_vote"] == -1)

    r = s.post(f"{BASE}/lineups/{lineup1_id}/rate/", json={"vote": 1})
    test(27, "POST rate +1 (again)", r.json()["vote"] == 1)

    # ─── COMMENTS ───
    print(f"\n{BOLD}── Комментарии ──{RESET}")

    r = s.post(f"{BASE}/lineups/{lineup1_id}/comments/", json={
        "content": "Супер раскидка!"
    })
    test(28, "POST comment", r.status_code == 201 and r.json()["content"] == "Супер раскидка!")

    r = s.get(f"{BASE}/lineups/{lineup1_id}/comments/")
    test(29, "GET comments", r.status_code == 200 and len(r.json()) >= 1)

    # ─── FAVORITES ───
    print(f"\n{BOLD}── Избранное ──{RESET}")

    r = s.post(f"{BASE}/lineups/{lineup1_id}/favorite/")
    test(30, "POST favorite", r.status_code == 201)

    r = s.post(f"{BASE}/lineups/{lineup1_id}/favorite/")
    test(31, "POST favorite (дубль) → 400", r.status_code == 400)

    r = s.get(f"{BASE}/lineups/{lineup1_id}/")
    test(32, "is_favorited=True в detail", r.json().get("is_favorited") is True)

    r = s.delete(f"{BASE}/lineups/{lineup1_id}/favorite/")
    test(33, "DELETE favorite", r.status_code == 200)

    r = s.get(f"{BASE}/lineups/{lineup1_id}/")
    test(34, "is_favorited=False после удаления", r.json().get("is_favorited") is False)

    # ─── POPULAR / RECENT ───
    print(f"\n{BOLD}── Популярные / Последние ──{RESET}")

    r = s.get(f"{BASE}/lineups/popular/")
    test(35, "GET /popular/", r.status_code == 200 and len(r.json()) > 0)

    r = s.get(f"{BASE}/lineups/recent/")
    test(36, "GET /recent/", r.status_code == 200 and len(r.json()) > 0)

    # ─── UPDATE / DELETE ───
    print(f"\n{BOLD}── Обновление / Удаление ──{RESET}")

    r = s.put(f"{BASE}/lineups/{lineup1_id}/", json={
        "map": map_id, "grenade_type": gt_smoke,
        "title": "Updated Smoke A",
        "side": "t", "difficulty": "medium",
        "video_url": "https://youtube.com/watch?v=aaa"
    })
    test(37, "PUT /lineups/{id}/", r.status_code == 200 and r.json()["title"] == "Updated Smoke A")

    r = s.delete(f"{BASE}/lineups/{lineup2_id}/")
    test(38, "DELETE /lineups/{id}/", r.status_code == 204)

    r = s.get(f"{BASE}/lineups/")
    test(39, "После удаления count=2", r.json()["count"] == 2)

    # ─── ANONYMOUS после создания ───
    print(f"\n{BOLD}── Аноним после создания ──{RESET}")

    s2 = requests.Session()  # Новая сессия без авторизации

    r = s2.get(f"{BASE}/lineups/")
    # Аноним видит только одобренные (наши НЕ одобрены)
    test(40, "Аноним: GET /lineups/ count=0 (не одобрены)", r.json()["count"] == 0)

    r = s2.get(f"{BASE}/lineups/popular/")
    test(41, "Аноним: GET /popular/", r.status_code == 200)

    # ─── ИТОГО ───
    total = passed + failed
    print(f"\n{BOLD}{'=' * 60}")
    print(f"  ИТОГО: {total} тестов")
    print(f"  {GREEN}✅ {passed} PASS{RESET} | {RED}❌ {failed} FAIL{RESET}")
    print(f"{'=' * 60}")

    if failed == 0:
        print(f"\n{GREEN}{BOLD}🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ! Бэкенд полностью работает!{RESET}\n")
    else:
        print(f"\n{YELLOW}{BOLD}⚠️ {failed} тест(ов) провалились{RESET}\n")

    return failed == 0


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
