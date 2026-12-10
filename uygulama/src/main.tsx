import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import './stil/tokenlar.css';
import './stil/temel.css';
import { App } from './App';

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
