import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useWallet } from './contexts/WalletContext';
import WalletSetup from './components/WalletSetup';
import ProfileSetup from './components/ProfileSetup';
import Dashboard from './components/Dashboard';
import Channel from './components/Channel';
import Layout from './components/Layout';

function App() {
  const { wallet, profile, loading } = useWallet();

  if (loading) {
    return (
      <div className="loading-screen">
        <div className="loading-spinner"></div>
        <p>Loading Wallet Chat...</p>
      </div>
    );
  }

  return (
    <Routes>
      <Route
        path="/"
        element={
          !wallet ? (
            <WalletSetup />
          ) : !profile ? (
            <ProfileSetup />
          ) : (
            <Navigate to="/dashboard" replace />
          )
        }
      />
      <Route
        path="/dashboard"
        element={
          wallet && profile ? (
            <Layout>
              <Dashboard />
            </Layout>
          ) : (
            <Navigate to="/" replace />
          )
        }
      />
      <Route
        path="/channel/:channelId"
        element={
          wallet && profile ? (
            <Layout>
              <Channel />
            </Layout>
          ) : (
            <Navigate to="/" replace />
          )
        }
      />
    </Routes>
  );
}

export default App;
