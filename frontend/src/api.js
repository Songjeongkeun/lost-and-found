export const SAVE_FAILED = '저장하지 못했습니다. 다시 시도해 주세요';

export class ApiError extends Error {
  constructor(status, message, field) {
    super(message);
    this.status = status;
    this.field = field || null;
  }
}

async function request(url, options) {
  let response;
  try {
    response = await fetch(url, options);
  } catch {
    throw new ApiError(0, SAVE_FAILED);
  }
  let body = null;
  try {
    body = await response.json();
  } catch {
    body = null;
  }
  if (!response.ok) {
    const message = body && typeof body.detail === 'string' ? body.detail : SAVE_FAILED;
    throw new ApiError(response.status, message, body && body.field);
  }
  return body;
}

function postJson(url, payload) {
  return request(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
}

export function listItems({ q = '', category = '전체' } = {}) {
  const params = new URLSearchParams();
  if (q.trim()) params.set('q', q.trim());
  if (category && category !== '전체') params.set('category', category);
  const qs = params.toString();
  return request(`/api/items${qs ? `?${qs}` : ''}`);
}

export function createItem(values) {
  return postJson('/api/items', values);
}

export function claimItem(id, claimedBy) {
  return postJson(`/api/items/${id}/claim`, { claimed_by: claimedBy });
}

export function revertItem(id) {
  return request(`/api/items/${id}/revert`, { method: 'POST' });
}
