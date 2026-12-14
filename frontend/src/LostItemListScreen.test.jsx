import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom/vitest';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import LostItemListScreen from './LostItemListScreen.jsx';

const STORED = '보관 중';
const FOUND = '주인 찾음';

function seed() {
  const base = { description: null, claimed_by: null, claimed_on: null, status: STORED };
  return [
    { ...base, id: 1, name: '노트북 충전기', category: '전자기기', found_place: '2층 라운지', registered_on: '2026-12-09', retention_due_on: '2027-01-08' },
    {
      ...base, id: 2, name: '네이비 후드 집업', category: '옷·가방', found_place: '5층 휴게실',
      registered_on: '2026-12-11', retention_due_on: '2027-01-10',
      status: FOUND, claimed_by: '김민지', claimed_on: '2026-12-12',
    },
    { ...base, id: 3, name: '검정 카드지갑', category: '지갑·카드', found_place: '1층 로비', registered_on: '2026-12-12', retention_due_on: '2027-01-11' },
    { ...base, id: 4, name: '무선 이어폰 USB', category: '전자기기', found_place: '3층 회의실 A', description: '흰색 충전 케이스', registered_on: '2026-12-13', retention_due_on: '2027-01-12' },
  ];
}

// 서버를 흉내 내는 fetch. 상태 변경 규칙(409 등)은 API 명세와 같다.
function installFakeServer() {
  const state = { items: seed(), calls: [] };
  const respond = (status, body) => ({ ok: status < 400, status, json: async () => body });
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url, options = {}) => {
      const u = new URL(url, 'http://localhost');
      const method = options.method || 'GET';
      state.calls.push(`${method} ${u.pathname}`);
      if (method === 'GET' && u.pathname === '/api/items') {
        const q = (u.searchParams.get('q') || '').toLowerCase();
        const cat = u.searchParams.get('category');
        const items = state.items
          .filter((i) => i.name.toLowerCase().includes(q) && (!cat || i.category === cat))
          .sort((a, b) => b.id - a.id)
          .map((i) => ({ ...i }));
        return respond(200, {
          stored_count: state.items.filter((i) => i.status === STORED).length,
          items,
        });
      }
      const m = u.pathname.match(/^\/api\/items\/(\d+)\/(claim|revert)$/);
      const item = m && state.items.find((i) => i.id === Number(m[1]));
      if (!item) return respond(404, { detail: '물건을 찾을 수 없습니다' });
      if (m[2] === 'claim') {
        if (item.status === FOUND) return respond(409, { detail: '이미 주인이 찾아간 물건입니다' });
        item.status = FOUND;
        item.claimed_by = JSON.parse(options.body).claimed_by;
        item.claimed_on = '2026-12-14';
        return respond(200, { ...item });
      }
      if (item.status === STORED) return respond(409, { detail: '보관 중인 물건은 되돌릴 수 없습니다' });
      item.status = STORED;
      item.claimed_by = null;
      item.claimed_on = null;
      return respond(200, { ...item });
    })
  );
  return state;
}

const card = (id) => screen.getByTestId(`item-${id}`);
const names = () =>
  screen.getAllByTestId(/^item-/).map((el) => el.querySelector('.card-name').textContent);
const NAME_INPUT = '받아 가는 사람 이름 (20자 이하)';

let server;
beforeEach(() => {
  server = installFakeServer();
});
afterEach(() => {
  vi.unstubAllGlobals();
});

describe('분실물 목록 화면', () => {
  it('AC-001-01 모든 물건을 필드와 함께 최근 등록 순으로 보여 준다', async () => {
    render(<LostItemListScreen onRegister={() => {}} />);
    await screen.findByText('무선 이어폰 USB');
    expect(names()).toEqual(['무선 이어폰 USB', '검정 카드지갑', '네이비 후드 집업', '노트북 충전기']);
    const first = within(card(4));
    expect(first.getByText('전자기기')).toBeInTheDocument();
    expect(first.getByText(/발견 장소\s+3층 회의실 A/)).toBeInTheDocument();
    expect(first.getByText(/등록일\s+2026\.12\.13/)).toBeInTheDocument();
    expect(first.getByText('보관 중')).toBeInTheDocument();
    expect(first.getByText(/보관 기한\s+2027\.01\.12/)).toBeInTheDocument();
    expect(screen.getByText('3개')).toBeInTheDocument();
  });

  it('AC-001-02 검색어가 이름에 들어 있는 물건만 보여 준다(대소문자 무시)', async () => {
    const user = userEvent.setup();
    render(<LostItemListScreen onRegister={() => {}} />);
    await screen.findByText('무선 이어폰 USB');
    await user.type(screen.getByLabelText('검색어 (물건 이름)'), 'usb');
    await waitFor(() => expect(names()).toEqual(['무선 이어폰 USB']));
  });

  it('AC-001-03 분류를 고르면 그 분류만, 전체를 고르면 모두 보여 준다', async () => {
    const user = userEvent.setup();
    render(<LostItemListScreen onRegister={() => {}} />);
    await screen.findByText('무선 이어폰 USB');
    expect(screen.getByRole('button', { name: '전체' })).toHaveAttribute('aria-pressed', 'true');
    await user.click(screen.getByRole('button', { name: '지갑·카드' }));
    await waitFor(() => expect(names()).toEqual(['검정 카드지갑']));
    await user.click(screen.getByRole('button', { name: '전체' }));
    await waitFor(() => expect(names()).toHaveLength(4));
  });

  it('AC-001-04 결과가 없으면 안내 문구를 보여 준다', async () => {
    const user = userEvent.setup();
    render(<LostItemListScreen onRegister={() => {}} />);
    await screen.findByText('무선 이어폰 USB');
    await user.type(screen.getByLabelText('검색어 (물건 이름)'), '없는물건');
    expect(await screen.findByText('조건에 맞는 물건이 없습니다')).toBeInTheDocument();
  });

  it('AC-003-01 받아 가는 사람 이름을 입력해 처리하면 주인 찾음과 이름·처리일이 나타난다', async () => {
    const user = userEvent.setup();
    render(<LostItemListScreen onRegister={() => {}} />);
    await screen.findByText('무선 이어폰 USB');
    await user.type(within(card(4)).getByLabelText(NAME_INPUT), '홍길동');
    await user.click(within(card(4)).getByRole('button', { name: '주인 찾음' }));
    await waitFor(() => expect(within(card(4)).getByText(/홍길동/)).toBeInTheDocument());
    expect(within(card(4)).getByText('주인 찾음')).toBeInTheDocument();
    expect(within(card(4)).getByText(/처리일\s+2026\.12\.14/)).toBeInTheDocument();
    expect(await screen.findByText('2개')).toBeInTheDocument();
  });

  it('AC-003-02 이름이 비어 있으면 오류를 보여 주고 요청하지 않는다', async () => {
    const user = userEvent.setup();
    render(<LostItemListScreen onRegister={() => {}} />);
    await screen.findByText('무선 이어폰 USB');
    await user.type(within(card(4)).getByLabelText(NAME_INPUT), '   ');
    await user.click(within(card(4)).getByRole('button', { name: '주인 찾음' }));
    expect(within(card(4)).getByText('받아 가는 사람 이름을 입력해 주세요')).toBeInTheDocument();
    expect(server.calls.some((c) => c.includes('/claim'))).toBe(false);
    expect(server.items.find((i) => i.id === 4).status).toBe(STORED);
  });

  it('AC-003-03 주인 찾음인 물건에는 주인 찾음 버튼이 없고, 오래된 화면에서 처리하면 409 문구 후 새로 불러온다', async () => {
    const user = userEvent.setup();
    render(<LostItemListScreen onRegister={() => {}} />);
    await screen.findByText('무선 이어폰 USB');
    expect(within(card(2)).queryByRole('button', { name: '주인 찾음' })).toBeNull();

    // 화면은 아직 모르지만 다른 사람이 먼저 처리함
    const item = server.items.find((i) => i.id === 4);
    item.status = FOUND;
    item.claimed_by = '다른 사람';
    item.claimed_on = '2026-12-14';
    await user.type(within(card(4)).getByLabelText(NAME_INPUT), '홍길동');
    await user.click(within(card(4)).getByRole('button', { name: '주인 찾음' }));
    expect(await within(card(4)).findByText('이미 주인이 찾아간 물건입니다')).toBeInTheDocument();
    await waitFor(() => expect(within(card(4)).getByText(/다른 사람/)).toBeInTheDocument());
    expect(within(card(4)).queryByRole('button', { name: '주인 찾음' })).toBeNull();
    expect(item.claimed_by).toBe('다른 사람');
  });

  it('AC-003-04 새로고침(다시 그리기) 후에도 주인 찾음 상태와 이름이 남아 있다', async () => {
    const user = userEvent.setup();
    const first = render(<LostItemListScreen onRegister={() => {}} />);
    await screen.findByText('무선 이어폰 USB');
    await user.type(within(card(4)).getByLabelText(NAME_INPUT), '홍길동');
    await user.click(within(card(4)).getByRole('button', { name: '주인 찾음' }));
    await waitFor(() => expect(within(card(4)).getByText(/홍길동/)).toBeInTheDocument());
    first.unmount();

    render(<LostItemListScreen onRegister={() => {}} />);
    await screen.findByText('무선 이어폰 USB');
    expect(within(card(4)).getByText('주인 찾음')).toBeInTheDocument();
    expect(within(card(4)).getByText(/홍길동/)).toBeInTheDocument();
  });

  it('AC-004-01 되돌리면 보관 중이 되고 받아 간 사람 이름과 처리일이 사라진다', async () => {
    const user = userEvent.setup();
    render(<LostItemListScreen onRegister={() => {}} />);
    await screen.findByText('네이비 후드 집업');
    expect(within(card(2)).getByText(/김민지/)).toBeInTheDocument();
    await user.click(within(card(2)).getByRole('button', { name: '되돌리기' }));
    await waitFor(() => expect(within(card(2)).getByText('보관 중')).toBeInTheDocument());
    expect(within(card(2)).queryByText(/김민지/)).toBeNull();
    expect(within(card(2)).queryByText(/처리일/)).toBeNull();
  });

  it('AC-004-02 되돌린 물건은 다시 주인 찾음 처리를 할 수 있다', async () => {
    const user = userEvent.setup();
    render(<LostItemListScreen onRegister={() => {}} />);
    await screen.findByText('네이비 후드 집업');
    await user.click(within(card(2)).getByRole('button', { name: '되돌리기' }));
    const input = await within(card(2)).findByLabelText(NAME_INPUT);
    await user.type(input, '이서연');
    await user.click(within(card(2)).getByRole('button', { name: '주인 찾음' }));
    await waitFor(() => expect(within(card(2)).getByText(/이서연/)).toBeInTheDocument());
  });

  it('AC-004-03 보관 중인 물건에는 되돌리기 버튼이 없다', async () => {
    render(<LostItemListScreen onRegister={() => {}} />);
    await screen.findByText('무선 이어폰 USB');
    for (const id of [1, 3, 4]) {
      expect(within(card(id)).queryByRole('button', { name: '되돌리기' })).toBeNull();
    }
    expect(within(card(2)).getByRole('button', { name: '되돌리기' })).toBeInTheDocument();
  });
});
