import React, { useState } from 'react';
import { useWallet } from '../contexts/WalletContext';

function WalletSetup() {
  const { createWallet, importWallet, importFromMnemonic } = useWallet();
  const [mode, setMode] = useState('choose'); // choose, create, import-key, import-mnemonic
  const [privateKey, setPrivateKey] = useState('');
  const [mnemonic, setMnemonic] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [newWalletInfo, setNewWalletInfo] = useState(null);

  const handleCreateWallet = async () => {
    setLoading(true);
    setError('');
    try {
      const wallet = await createWallet();
      setNewWalletInfo(wallet);
      setMode('created');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleImportPrivateKey = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      await importWallet(privateKey);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleImportMnemonic = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      await importFromMnemonic(mnemonic);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const renderChoose = () => (
    <div className="wallet-setup-options">
      <h1>Welcome to Wallet Chat</h1>
      <p className="subtitle">Your wallet is your identity. Connect and chat with ambient audio presence.</p>

      <div className="options-grid">
        <button className="option-card" onClick={handleCreateWallet} disabled={loading}>
          <div className="option-icon">+</div>
          <h3>Create New Wallet</h3>
          <p>Generate a new wallet as your identity</p>
        </button>

        <button className="option-card" onClick={() => setMode('import-key')} disabled={loading}>
          <div className="option-icon">K</div>
          <h3>Import Private Key</h3>
          <p>Use an existing wallet's private key</p>
        </button>

        <button className="option-card" onClick={() => setMode('import-mnemonic')} disabled={loading}>
          <div className="option-icon">M</div>
          <h3>Import Mnemonic</h3>
          <p>Recover wallet from 12/24 word phrase</p>
        </button>
      </div>

      {error && <p className="error-message">{error}</p>}
    </div>
  );

  const renderCreated = () => (
    <div className="wallet-created">
      <h1>Wallet Created!</h1>
      <p className="warning">Save your private key securely. You will need it to recover your wallet.</p>

      <div className="wallet-info">
        <div className="info-field">
          <label>Wallet Address</label>
          <code>{newWalletInfo?.address}</code>
        </div>
        <div className="info-field">
          <label>Private Key (Keep Secret!)</label>
          <code className="private-key">{newWalletInfo?.privateKey}</code>
        </div>
      </div>

      <button className="btn-primary" onClick={() => setMode('choose')}>
        Continue to Profile Setup
      </button>
    </div>
  );

  const renderImportKey = () => (
    <div className="import-form">
      <button className="back-btn" onClick={() => setMode('choose')}>&larr; Back</button>
      <h1>Import Private Key</h1>
      <form onSubmit={handleImportPrivateKey}>
        <div className="form-field">
          <label>Private Key</label>
          <input
            type="password"
            value={privateKey}
            onChange={(e) => setPrivateKey(e.target.value)}
            placeholder="Enter your private key (0x...)"
            disabled={loading}
          />
        </div>
        {error && <p className="error-message">{error}</p>}
        <button type="submit" className="btn-primary" disabled={loading || !privateKey}>
          {loading ? 'Importing...' : 'Import Wallet'}
        </button>
      </form>
    </div>
  );

  const renderImportMnemonic = () => (
    <div className="import-form">
      <button className="back-btn" onClick={() => setMode('choose')}>&larr; Back</button>
      <h1>Import Mnemonic Phrase</h1>
      <form onSubmit={handleImportMnemonic}>
        <div className="form-field">
          <label>Recovery Phrase</label>
          <textarea
            value={mnemonic}
            onChange={(e) => setMnemonic(e.target.value)}
            placeholder="Enter your 12 or 24 word recovery phrase"
            rows={4}
            disabled={loading}
          />
        </div>
        {error && <p className="error-message">{error}</p>}
        <button type="submit" className="btn-primary" disabled={loading || !mnemonic}>
          {loading ? 'Importing...' : 'Import Wallet'}
        </button>
      </form>
    </div>
  );

  return (
    <div className="wallet-setup-container">
      <div className="wallet-setup-card">
        {mode === 'choose' && renderChoose()}
        {mode === 'created' && renderCreated()}
        {mode === 'import-key' && renderImportKey()}
        {mode === 'import-mnemonic' && renderImportMnemonic()}
      </div>
    </div>
  );
}

export default WalletSetup;
