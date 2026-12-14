import { useState } from 'react';
import { createItem, SAVE_FAILED } from './api.js';

const CATEGORIES = ['전자기기', '지갑·카드', '옷·가방', '기타'];
const DEFAULT_CATEGORY = '기타';
const NAME_REQUIRED = '물건 이름을 입력해 주세요';
const PLACE_REQUIRED = '발견 장소를 입력해 주세요';

export default function LostItemRegisterScreen({ onDone }) {
  const [name, setName] = useState('');
  const [category, setCategory] = useState(DEFAULT_CATEGORY);
  const [foundPlace, setFoundPlace] = useState('');
  const [description, setDescription] = useState('');
  const [errors, setErrors] = useState({});
  const [saveError, setSaveError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    if (submitting) return;
    const nextErrors = {};
    if (!name.trim()) nextErrors.name = NAME_REQUIRED;
    if (!foundPlace.trim()) nextErrors.found_place = PLACE_REQUIRED;
    setErrors(nextErrors);
    setSaveError('');
    if (Object.keys(nextErrors).length > 0) return; // 입력한 내용은 그대로 유지

    setSubmitting(true);
    try {
      await createItem({
        name: name.trim(),
        category,
        found_place: foundPlace.trim(),
        description: description.trim(),
      });
      onDone();
    } catch (e) {
      if (e.status === 422 && (e.field === 'name' || e.field === 'found_place')) {
        setErrors({ [e.field]: e.message });
      } else if (e.status === 422) {
        setSaveError(e.message);
      } else {
        setSaveError(SAVE_FAILED);
      }
      setSubmitting(false);
    }
  }

  return (
    <section className="screen">
      <form className="register-form" onSubmit={handleSubmit} noValidate>
        <h1>분실물 등록</h1>

        <div className="field">
          <div className="field-head">
            <div>
              <label htmlFor="item-name">물건 이름</label>
              <span className="req" aria-hidden="true">*</span>
            </div>
            <span className="count">{`${name.length} / 50`}</span>
          </div>
          <input
            id="item-name"
            type="text"
            maxLength={50}
            placeholder="물건 이름을 입력해 주세요"
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
          {errors.name && <p className="error">{errors.name}</p>}
        </div>

        <div className="field">
          <div className="field-head">
            <div>
              <label htmlFor="item-category">분류</label>
              <span className="req" aria-hidden="true">*</span>
            </div>
          </div>
          <select
            id="item-category"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
          >
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <div className="field-head">
            <div>
              <label htmlFor="item-place">발견 장소</label>
              <span className="req" aria-hidden="true">*</span>
            </div>
            <span className="count">{`${foundPlace.length} / 50`}</span>
          </div>
          <input
            id="item-place"
            type="text"
            maxLength={50}
            placeholder="발견 장소를 입력해 주세요"
            value={foundPlace}
            onChange={(e) => setFoundPlace(e.target.value)}
          />
          {errors.found_place && <p className="error">{errors.found_place}</p>}
        </div>

        <div className="field">
          <div className="field-head">
            <div>
              <label htmlFor="item-description">설명</label>
              <span className="opt">(선택)</span>
            </div>
            <span className="count">{`${description.length} / 200`}</span>
          </div>
          <textarea
            id="item-description"
            maxLength={200}
            placeholder="색상이나 특징을 입력해 주세요"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </div>

        {saveError && (
          <p className="error" role="alert">
            {saveError}
          </p>
        )}

        <div className="form-actions">
          <button type="button" className="btn" onClick={onDone}>
            취소
          </button>
          <button type="submit" className="btn primary" disabled={submitting}>
            등록
          </button>
        </div>
      </form>
    </section>
  );
}
