import { useState } from 'react';
import { createItem, SAVE_FAILED } from '../api.js';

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
    if (Object.keys(nextErrors).length > 0) return; // 입력값은 그대로 유지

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
      <h1>분실물 등록</h1>
      <form onSubmit={handleSubmit} noValidate>
        <label className="field">
          물건 이름 (필수, 50자 이하)
          <input type="text" maxLength={50} value={name} onChange={(e) => setName(e.target.value)} />
        </label>
        {errors.name && <p className="error">{errors.name}</p>}

        <label className="field">
          분류 (필수: 전자기기, 지갑·카드, 옷·가방, 기타)
          <select value={category} onChange={(e) => setCategory(e.target.value)}>
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </label>

        <label className="field">
          발견 장소 (필수, 50자 이하)
          <input
            type="text"
            maxLength={50}
            value={foundPlace}
            onChange={(e) => setFoundPlace(e.target.value)}
          />
        </label>
        {errors.found_place && <p className="error">{errors.found_place}</p>}

        <label className="field">
          설명 (선택, 200자 이하)
          <textarea
            maxLength={200}
            rows={4}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </label>

        {saveError && (
          <p className="error" role="alert">
            {saveError}
          </p>
        )}

        <div className="form-actions">
          <button type="submit" className="primary" disabled={submitting}>
            등록
          </button>
          <button type="button" onClick={onDone}>
            취소
          </button>
        </div>
      </form>
    </section>
  );
}
