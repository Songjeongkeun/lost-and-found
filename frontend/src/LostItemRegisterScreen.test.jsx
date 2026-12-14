import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom/vitest';
import { afterEach, describe, expect, it, vi } from 'vitest';
import LostItemRegisterScreen from './LostItemRegisterScreen.jsx';

function stubFetch(status, body) {
  const fn = vi.fn(async () => ({ ok: status < 400, status, json: async () => body }));
  vi.stubGlobal('fetch', fn);
  return fn;
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('분실물 등록 화면', () => {
  it('AC-002-01 기본 분류는 기타이고, 입력 후 등록하면 서버로 보내고 목록으로 이동한다', async () => {
    const user = userEvent.setup();
    const onDone = vi.fn();
    const fetchMock = stubFetch(201, { id: 1 });
    render(<LostItemRegisterScreen onDone={onDone} />);

    expect(screen.getByLabelText('분류')).toHaveValue('기타');
    await user.type(screen.getByLabelText('물건 이름'), '  우산  ');
    await user.selectOptions(screen.getByLabelText('분류'), '전자기기');
    await user.type(screen.getByLabelText('발견 장소'), '1층 로비');
    await user.click(screen.getByRole('button', { name: '등록' }));

    await waitFor(() => expect(onDone).toHaveBeenCalledTimes(1));
    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toBe('/api/items');
    expect(options.method).toBe('POST');
    expect(JSON.parse(options.body)).toEqual({
      name: '우산',
      category: '전자기기',
      found_place: '1층 로비',
      description: '',
    });
  });

  it('AC-002-03 이름과 발견 장소가 비어 있으면 입력칸 아래에 오류를 보여 주고 요청하지 않는다', async () => {
    const user = userEvent.setup();
    const onDone = vi.fn();
    const fetchMock = stubFetch(201, {});
    render(<LostItemRegisterScreen onDone={onDone} />);

    await user.type(screen.getByLabelText('물건 이름'), '   ');
    await user.click(screen.getByRole('button', { name: '등록' }));
    expect(screen.getByText('물건 이름을 입력해 주세요')).toBeInTheDocument();
    expect(screen.getByText('발견 장소를 입력해 주세요')).toBeInTheDocument();
    expect(fetchMock).not.toHaveBeenCalled();
    expect(onDone).not.toHaveBeenCalled();
  });

  it('AC-002-03 이미 입력한 내용은 유지하고 비어 있는 칸만 오류를 보여 준다', async () => {
    const user = userEvent.setup();
    const fetchMock = stubFetch(201, {});
    render(<LostItemRegisterScreen onDone={() => {}} />);

    await user.type(screen.getByLabelText('물건 이름'), '지갑');
    await user.type(screen.getByLabelText('설명'), '검정색');
    await user.click(screen.getByRole('button', { name: '등록' }));
    expect(screen.queryByText('물건 이름을 입력해 주세요')).toBeNull();
    expect(screen.getByText('발견 장소를 입력해 주세요')).toBeInTheDocument();
    expect(screen.getByLabelText('물건 이름')).toHaveValue('지갑');
    expect(screen.getByLabelText('설명')).toHaveValue('검정색');
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it('AC-002-04 저장에 실패하면 안내 문구를 보여 주고 입력값을 유지하며 이동하지 않는다', async () => {
    const user = userEvent.setup();
    const onDone = vi.fn();
    stubFetch(500, { detail: '저장하지 못했습니다. 다시 시도해 주세요' });
    render(<LostItemRegisterScreen onDone={onDone} />);

    await user.type(screen.getByLabelText('물건 이름'), '우산');
    await user.type(screen.getByLabelText('발견 장소'), '1층');
    await user.click(screen.getByRole('button', { name: '등록' }));

    expect(await screen.findByText('저장하지 못했습니다. 다시 시도해 주세요')).toBeInTheDocument();
    expect(screen.getByLabelText('물건 이름')).toHaveValue('우산');
    expect(screen.getByLabelText('발견 장소')).toHaveValue('1층');
    expect(onDone).not.toHaveBeenCalled();
    expect(screen.getByRole('button', { name: '등록' })).toBeEnabled();
  });

  it('AC-002-01 취소하면 등록하지 않고 목록으로 이동한다', async () => {
    const user = userEvent.setup();
    const onDone = vi.fn();
    const fetchMock = stubFetch(201, {});
    render(<LostItemRegisterScreen onDone={onDone} />);
    await user.click(screen.getByRole('button', { name: '취소' }));
    expect(onDone).toHaveBeenCalledTimes(1);
    expect(fetchMock).not.toHaveBeenCalled();
  });
});
