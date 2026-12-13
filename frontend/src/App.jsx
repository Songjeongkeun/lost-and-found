import { useState } from 'react';
import LostItemListScreen from './screens/LostItemListScreen.jsx';
import LostItemRegisterScreen from './screens/LostItemRegisterScreen.jsx';

export default function App() {
  const [screen, setScreen] = useState('list'); // 'list' = SCR-001, 'register' = SCR-002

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
