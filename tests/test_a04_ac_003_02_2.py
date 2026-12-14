"""화면 테스트(Vitest)로 AC-003-02 빈 받아 가는 사람 이름 처리 방지 검증."""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT / "frontend"
SRC_DIR = FRONTEND_DIR / "src"

JSX_TEST = """import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom/vitest';
import { afterEach, describe, expect, it, vi } from 'vitest';
import LostItemListScreen from './LostItemListScreen.jsx';

describe('AC-003-02 화면 검증', () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it('받아 가는 사람 이름이 비어 있거나 공백뿐이면 처리되지 않는다', async () => {
    const calls = [];
    const items = [
      {
        id: 1,
        name: '무선 이어폰',
        category: '전자기기',
        found_place: '3층 회의실 A',
        description: null,
        registered_on: '2026-12-13',
        retention_due_on: '2027-01-12',
        status: '보관 중',
        claimed_by: null,
        claimed_on: null,
      },
    ];

    vi.stubGlobal(
      'fetch',
      vi.fn(async (url, options = {}) => {
        const method = options.method || 'GET';
        calls.push({ method, url: String(url) });
        if (method === 'GET' && String(url).startsWith('/api/items')) {
          return {
            ok: true,
            status: 200,
            json: async () => ({ stored_count: 1, items }),
          };
        }
        return {
          ok: false,
          status: 500,
          json: async () => ({ detail: 'unexpected call' }),
        };
      })
    );

    const user = userEvent.setup();
    render(<LostItemListScreen onRegister={() => {}} />);

    await screen.findByText('무선 이어폰');
    const itemCard = screen.getByTestId('item-1');
    const nameInput = within(itemCard).getByLabelText('받아 가는 사람 이름 (20자 이하)');
    const claimButton = within(itemCard).getByRole('button', { name: '주인 찾음' });

    await user.click(claimButton);
    expect(within(itemCard).getByRole('alert')).toHaveTextContent(
      '받아 가는 사람 이름을 입력해 주세요'
    );
    expect(calls.some((c) => c.url.includes('/claim'))).toBe(false);
    expect(within(itemCard).getByText('보관 중')).toBeInTheDocument();
    expect(screen.getByText('1개')).toBeInTheDocument();

    await user.type(nameInput, '   ');
    await user.click(claimButton);
    expect(within(itemCard).getByRole('alert')).toHaveTextContent(
      '받아 가는 사람 이름을 입력해 주세요'
    );
    expect(calls.some((c) => c.url.includes('/claim'))).toBe(false);
    expect(within(itemCard).getByText('보관 중')).toBeInTheDocument();
    expect(within(itemCard).getByRole('button', { name: '주인 찾음' })).toBeInTheDocument();
    expect(screen.getByText('1개')).toBeInTheDocument();
  });
});
"""


def test_AC_003_02_prevent_claim_when_recipient_name_empty():
    vitest_mjs = FRONTEND_DIR / "node_modules" / "vitest" / "vitest.mjs"
    node_bin = shutil.which("node")
    npx_bin = shutil.which("npx")

    with tempfile.NamedTemporaryFile(
        dir=SRC_DIR,
        prefix="tmp_ac_003_02_",
        suffix=".test.jsx",
        mode="w",
        encoding="utf-8",
        delete=False,
    ) as tmp:
        tmp.write(JSX_TEST)
        temp_test_path = Path(tmp.name)

    try:
        rel_path = temp_test_path.relative_to(FRONTEND_DIR).as_posix()
        if vitest_mjs.is_file() and node_bin:
            cmd = [node_bin, str(vitest_mjs), "run", rel_path]
        elif npx_bin:
            cmd = [npx_bin, "vitest", "run", rel_path]
        else:
            raise AssertionError("Node.js 또는 Vitest 실행 환경을 찾을 수 없습니다.")

        env = {**os.environ, "NO_COLOR": "1"}
        result = subprocess.run(
            cmd,
            cwd=FRONTEND_DIR,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        assert result.returncode == 0, f"화면 테스트 실패:\n{result.stdout}\n{result.stderr}"
        assert "1 passed" in result.stdout
    finally:
        temp_test_path.unlink(missing_ok=True)
