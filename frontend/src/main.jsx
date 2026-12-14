import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import LostItemListScreen from './LostItemListScreen.jsx';
import LostItemRegisterScreen from './LostItemRegisterScreen.jsx';
import './styles.css';

function Root() {
  // 'list' = SCR-001 분실물 목록, 'register' = SCR-002 분실물 등록
  const [screen, setScreen] = useState('list');

  return (
    <main className="app">
      {screen === 'register' ? (
        <LostItemRegisterScreen onDone={() => setScreen('list')} />
      ) : (
        <LostItemListScreen onRegister={() => setScreen('register')} />
      )}
    </main>
  );
}

createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <Root />
  </React.StrictMode>
);
