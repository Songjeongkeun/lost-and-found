import socket
import subprocess
import threading
import time
from pathlib import Path

import httpx
import uvicorn

from app.main import create_app


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _ensure_frontend_dist(frontend_dir: Path) -> Path:
    dist_dir = frontend_dir / "dist"
    if not (dist_dir / "index.html").is_file():
        subprocess.run(["npm", "run", "build"], cwd=frontend_dir, check=True)
    return dist_dir


def test_AC_003_03_hide_claim_button_for_claimed_item(client):
    root = Path(__file__).resolve().parent.parent
    frontend_dir = root / "frontend"

    try:
        from playwright.sync_api import expect, sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch()
            dist_dir = _ensure_frontend_dist(frontend_dir)
            port = _find_free_port()
            base_url = f"http://127.0.0.1:{port}"
            server = uvicorn.Server(
                uvicorn.Config(create_app(dist_dir=dist_dir), host="127.0.0.1", port=port, log_level="error")
            )
            thread = threading.Thread(target=server.run, daemon=True)
            thread.start()

            try:
                deadline = time.monotonic() + 10.0
                while time.monotonic() < deadline:
                    try:
                        if httpx.get(f"{base_url}/health", timeout=0.5).status_code == 200:
                            break
                    except httpx.HTTPError:
                        time.sleep(0.1)
                else:
                    raise AssertionError("서버가 제한 시간 내에 시작되지 않았습니다")

                claimed_res = httpx.post(
                    f"{base_url}/api/items",
                    json={"name": "이미 찾은 우산", "category": "기타", "found_place": "1층 로비"},
                )
                assert claimed_res.status_code == 201
                claimed_id = claimed_res.json()["id"]
                assert (
                    httpx.post(
                        f"{base_url}/api/items/{claimed_id}/claim",
                        json={"claimed_by": "김민지"},
                    ).status_code
                    == 200
                )

                stale_res = httpx.post(
                    f"{base_url}/api/items",
                    json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실 A"},
                )
                assert stale_res.status_code == 201
                stale_id = stale_res.json()["id"]

                page = browser.new_page()
                page.goto(base_url, wait_until="networkidle")

                claimed_card = page.get_by_test_id(f"item-{claimed_id}")
                stale_card = page.get_by_test_id(f"item-{stale_id}")
                expect(claimed_card).to_be_visible()
                expect(stale_card).to_be_visible()

                # 이미 '주인 찾음'인 물건에는 주인 찾음 버튼과 입력칸이 나타나지 않는다.
                expect(claimed_card).to_contain_text("주인 찾음")
                expect(claimed_card).to_contain_text("김민지")
                expect(claimed_card.get_by_role("button", name="주인 찾음")).to_have_count(0)
                expect(claimed_card.get_by_label("받아 가는 사람 이름 (20자 이하)")).to_have_count(0)
                expect(claimed_card.get_by_role("button", name="되돌리기")).to_be_visible()

                # 이미 '주인 찾음'인 물건에 처리 요청을 보내도 처리되지 않는다.
                direct_conflict = httpx.post(
                    f"{base_url}/api/items/{claimed_id}/claim",
                    json={"claimed_by": "다른사람"},
                )
                assert direct_conflict.status_code == 409
                assert direct_conflict.json()["detail"] == "이미 주인이 찾아간 물건입니다"

                # 다른 사용자가 먼저 처리한 뒤, 오래된 화면에서 '주인 찾음'을 눌러도 처리되지 않는다.
                first_claim = httpx.post(
                    f"{base_url}/api/items/{stale_id}/claim",
                    json={"claimed_by": "먼저"},
                )
                assert first_claim.status_code == 200

                stale_card.get_by_label("받아 가는 사람 이름 (20자 이하)").fill("나중")
                stale_card.get_by_role("button", name="주인 찾음").click()

                expect(stale_card.get_by_role("alert")).to_contain_text("이미 주인이 찾아간 물건입니다")
                expect(stale_card).to_contain_text("먼저")
                expect(stale_card.get_by_role("button", name="주인 찾음")).to_have_count(0)

                items = {item["id"]: item for item in httpx.get(f"{base_url}/api/items").json()["items"]}
                assert items[claimed_id]["status"] == "주인 찾음"
                assert items[claimed_id]["claimed_by"] == "김민지"
                assert items[stale_id]["status"] == "주인 찾음"
                assert items[stale_id]["claimed_by"] == "먼저"
            finally:
                browser.close()
                server.should_exit = True
                thread.join(timeout=5)
            return
    except Exception as exc:
        if not isinstance(exc, ImportError) and "playwright" not in str(exc).lower() and "executable" not in str(exc).lower():
            raise

    # Playwright 브라우저를 쓸 수 없는 환경에서는 화면 단위 테스트(vitest)와 API 검증을 함께 수행한다.
    created = client.post(
        "/api/items",
        json={"name": "이미 찾은 우산", "category": "기타", "found_place": "1층 로비"},
    )
    assert created.status_code == 201
    item_id = created.json()["id"]
    assert client.post(f"/api/items/{item_id}/claim", json={"claimed_by": "김민지"}).status_code == 200

    duplicate = client.post(f"/api/items/{item_id}/claim", json={"claimed_by": "나중"})
    assert duplicate.status_code == 409
    assert duplicate.json()["detail"] == "이미 주인이 찾아간 물건입니다"
    stored = client.get("/api/items").json()["items"][0]
    assert stored["status"] == "주인 찾음"
    assert stored["claimed_by"] == "김민지"

    proc = subprocess.run(
        ["npx", "vitest", "run", "src/LostItemListScreen.test.jsx", "-t", "AC-003-03"],
        cwd=frontend_dir,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout + "\n" + proc.stderr
