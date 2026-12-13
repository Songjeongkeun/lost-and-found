import { useEffect, useState } from 'react';
import { claimItem, listItems, revertItem } from '../api.js';

const CATEGORIES = ['전체', '전자기기', '지갑·카드', '옷·가방', '기타'];
const STORED = '보관 중';
const FOUND = '주인 찾음';
const NAME_REQUIRED = '받아 가는 사람 이름을 입력해 주세요';

export default function LostItemListScreen({ onRegister }) {
  const [q, setQ] = useState('');
  const [category, setCategory] = useState('전체');
  const [data, setData] = useState({ stored_count: 0, items: [] });
  const [loaded, setLoaded] = useState(false);
  const [listError, setListError] = useState('');
  const [reloadKey, setReloadKey] = useState(0);
  const [names, setNames] = useState({});
  const [itemErrors, setItemErrors] = useState({});
  const [busyId, setBusyId] = useState(null);

  useEffect(() => {
    let ignore = false;
    listItems({ q, category })
      .then((result) => {
        if (ignore) return;
        setData(result);
        setListError('');
        setLoaded(true);
      })
      .catch((e) => {
        if (ignore) return;
        setListError(e.message);
        setLoaded(true);
      });
    return () => {
      ignore = true;
    };
  }, [q, category, reloadKey]);

  const reload = () => setReloadKey((k) => k + 1);
  const setItemError = (id, message) => setItemErrors((prev) => ({ ...prev, [id]: message }));

  async function handleClaim(item) {
    const name = (names[item.id] || '').trim();
    if (!name) {
      setItemError(item.id, NAME_REQUIRED);
      return;
    }
    setItemError(item.id, '');
    setBusyId(item.id);
    try {
      await claimItem(item.id, name);
      setNames((prev) => ({ ...prev, [item.id]: '' }));
      reload();
    } catch (e) {
      setItemError(item.id, e.message);
      if (e.status === 409 || e.status === 404) reload();
    } finally {
      setBusyId(null);
    }
  }

  async function handleRevert(item) {
    setItemError(item.id, '');
    setBusyId(item.id);
    try {
      await revertItem(item.id);
      reload();
    } catch (e) {
      setItemError(item.id, e.message);
      if (e.status === 409 || e.status === 404) reload();
    } finally {
      setBusyId(null);
    }
  }

  // 버튼의 data-item-id로 물건을 찾아 처리한다.
  function handleRevertClick(event) {
    const id = Number(event.currentTarget.dataset.itemId);
    const target = data.items.find((it) => it.id === id);
    if (target) handleRevert(target);
  }

  return (
    <section className="screen">
      <header className="screen-header">
        <h1>분실물 목록</h1>
        <button type="button" className="primary" onClick={onRegister}>
          물건 등록
        </button>
      </header>

      <p className="stored-count">
        보관 중인 물건 수: <strong>{data.stored_count}</strong>
      </p>

      <div className="filters">
        <label>
          검색어 (물건 이름)
          <input
            type="text"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="물건 이름"
          />
        </label>
        <label>
          분류
          <select value={category} onChange={(e) => setCategory(e.target.value)}>
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </label>
      </div>

      {listError && (
        <p className="error" role="alert">
          {listError}
        </p>
      )}

      {loaded && !listError && data.items.length === 0 && (
        <p className="empty">조건에 맞는 물건이 없습니다</p>
      )}

      {data.items.length > 0 && (
        <ul className="item-list" aria-label="분실물 목록 (최근 등록 순)">
          {data.items.map((item) => (
            <li key={item.id} className="item">
              <div className="item-head">
                <span className="item-name">{item.name}</span>
                <span className={item.status === STORED ? 'badge stored' : 'badge found'}>
                  {item.status}
                </span>
              </div>
              <dl className="item-fields">
                <dt>분류</dt>
                <dd>{item.category}</dd>
                <dt>발견 장소</dt>
                <dd>{item.found_place}</dd>
                {item.description && (
                  <>
                    <dt>설명</dt>
                    <dd>{item.description}</dd>
                  </>
                )}
                <dt>등록일</dt>
                <dd>{item.registered_on}</dd>
                <dt>보관 기한</dt>
                <dd>{item.retention_due_on}</dd>
                {item.claimed_by && (
                  <>
                    <dt>받아 간 사람</dt>
                    <dd>{item.claimed_by}</dd>
                    <dt>처리일</dt>
                    <dd>{item.claimed_on}</dd>
                  </>
                )}
              </dl>

              {item.status === STORED && (
                <div className="item-actions">
                  <input
                    type="text"
                    maxLength={20}
                    placeholder="받아 가는 사람 이름 (20자 이하)"
                    aria-label="받아 가는 사람 이름 (20자 이하)"
                    value={names[item.id] || ''}
                    onChange={(e) => setNames((prev) => ({ ...prev, [item.id]: e.target.value }))}
                  />
                  <button type="button" disabled={busyId === item.id} onClick={() => handleClaim(item)}>
                    주인 찾음
                  </button>
                </div>
              )}
              {item.status === FOUND && (
                <div className="item-actions">
                  <button type="button" disabled={busyId === item.id} data-item-id={item.id} onClick={handleRevertClick}>
                    되돌리기
                  </button>
                </div>
              )}
              {itemErrors[item.id] && (
                <p className="error" role="alert">
                  {itemErrors[item.id]}
                </p>
              )}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
