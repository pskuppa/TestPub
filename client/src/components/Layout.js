import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useWallet } from '../contexts/WalletContext';
import { useSocket } from '../contexts/SocketContext';

function Layout({ children }) {
  const { profile, disconnectWallet } = useWallet();
  const { connected } = useSocket();
  const location = useLocation();

  return (
    <div className="app-layout">
      <header className="app-header">
        <div className="header-left">
          <Link to="/dashboard" className="logo">
            Wallet Chat
          </Link>
          <span className={`connection-status ${connected ? 'online' : 'offline'}`}>
            {connected ? 'Connected' : 'Disconnected'}
          </span>
        </div>

        <div className="header-right">
          {profile && (
            <div className="user-info">
              <img src={profile.avatar} alt={profile.profileName} className="user-avatar" />
              <span className="user-name">{profile.profileName}</span>
              <span className="wallet-badge">
                {profile.walletAddress?.slice(0, 6)}...{profile.walletAddress?.slice(-4)}
              </span>
            </div>
          )}
          <button className="btn-disconnect" onClick={disconnectWallet}>
            Disconnect
          </button>
        </div>
      </header>

      <main className="app-main">
        {children}
      </main>
    </div>
  );
}

export default Layout;
