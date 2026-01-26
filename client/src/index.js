import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import App from './App';
import { WalletProvider } from './contexts/WalletContext';
import { SocketProvider } from './contexts/SocketContext';
import './styles/index.css';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <BrowserRouter>
      <WalletProvider>
        <SocketProvider>
          <App />
        </SocketProvider>
      </WalletProvider>
    </BrowserRouter>
  </React.StrictMode>
);
