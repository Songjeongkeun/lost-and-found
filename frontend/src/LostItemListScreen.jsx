import { useEffect, useState } from 'react';
import { claimItem, listItems, revertItem } from './api.js';

const CATEGORIES = ['전체', '전자기기', '지갑·카드', '옷·가방', '기타'];
const STORED = '보관 중';
const FOUND = '주인 찾음';
const NAME_REQUIRED = '받아 가는 사람 이름을 입력해 주세요';

function formatDate(value) {
  return value ? String(value).replaceAll('-', '.') : '';
}

function PlusIcon() {
  return (
    <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true">
      <path d="M10 4v12M4 10h12" stroke="#fff" strokeWidth="2" strokeLinecap="round" fill="none" />
    </svg>
  );
}

function SearchIcon() {
  return (
    <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true">
      <circle cx="9" cy="9" r="5.5" stroke="#5f6f70" strokeWidth="1.6" fill="none" />
      <path d="M13.5 13.5L17 17" stroke="#5f6f70" strokeWidth="1.6" strokeLinecap="round" />
    </svg>
  );
}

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

  return (
    <section className="screen">
      <div className="list-header">
        <div>
          <h1>분실물 목록</h1>
          <p className="stored-count">
            보관 중인 물건<strong>{data.stored_count}개</strong>
          </p>
        </div>
        <button type="button" className="btn primary" onClick={onRegister}>
          <PlusIcon />
          물건 등록
        </button>
      </div>

      <div className="search-box">
        <SearchIcon />
        <input
          type="text"
          aria-label="검색어 (물건 이름)"
          placeholder="물건 이름으로 검색"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
      </div>

      <div className="filter-row">
        <div className="chips" role="group" aria-label="분류">
          {CATEGORIES.map((c) => (
            <button
              key={c}
              type="button"
              className={c === category ? 'chip selected' : 'chip'}
              aria-pressed={c === category}
              onClick={() => setCategory(c)}
            >
              {c}
            </button>
          ))}
        </div>
        <span className="sort-label">최근 등록 순</span>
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
          {data.items.map((item) => {
            const isStored = item.status === STORED;
            const isFound = item.status === FOUND;
            return (
              <li
                key={item.id}
                data-testid={`item-${item.id}`}
                className={isFound ? 'card card-found' : 'card'}
              >
                <div className="card-main">
                  <div className="card-title-row">
                    <span className="card-name">{item.name}</span>
                    <span className="badge badge-category">{item.category}</span>
                    <span className={isStored ? 'badge badge-stored' : 'badge badge-found'}>
                      {item.status}
                    </span>
                  </div>
                  <p className="card-meta">
                    {`발견 장소  ${item.found_place}     ·     등록일  ${formatDate(item.registered_on)}`}
                  </p>
                  {item.description && <p className="card-desc">{item.description}</p>}
                  <p className="card-meta">{`보관 기한  ${formatDate(item.retention_due_on)}`}</p>
                </div>

                {isStored && (
                  <div className="card-side">
                    <input
                      type="text"
                      className="claim-input"
                      maxLength={20}
                      placeholder="받아 가는 사람 이름"
                      aria-label="받아 가는 사람 이름 (20자 이하)"
                      value={names[item.id] || ''}
                      onChange={(e) => setNames((prev) => ({ ...prev, [item.id]: e.target.value }))}
                    />
                    <button
                      type="button"
                      className="btn claim-btn"
                      disabled={busyId === item.id}
                      onClick={() => handleClaim(item)}
                    >
                      주인 찾음
                    </button>
                  </div>
                )}

                {isFound && (
                  <div className="card-side">
                    <p className="claim-info">
                      {`${item.claimed_by}   ·   처리일  ${formatDate(item.claimed_on)}`}
                    </p>
                    <button
                      type="button"
                      className="btn small"
                      disabled={busyId === item.id}
                      onClick={() => handleRevert(item)}
                    >
                      되돌리기
                    </button>
                  </div>
                )}

                {itemErrors[item.id] && (
                  <p className="error card-error" role="alert">
                    {itemErrors[item.id]}
                  </p>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}
