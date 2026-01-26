import React, { useState } from 'react';
import { useWallet } from '../contexts/WalletContext';

function ProfileSetup() {
  const { wallet, createProfile } = useWallet();
  const [profileName, setProfileName] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      await createProfile(profileName.trim());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const avatarUrl = `https://api.dicebear.com/7.x/identicon/svg?seed=${wallet?.address}`;

  return (
    <div className="profile-setup-container">
      <div className="profile-setup-card">
        <h1>Create Your Profile</h1>
        <p className="subtitle">Choose a unique profile name that others can use to find you.</p>

        <div className="avatar-preview">
          <img src={avatarUrl} alt="Avatar" />
          <p className="wallet-address">{wallet?.address?.slice(0, 6)}...{wallet?.address?.slice(-4)}</p>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-field">
            <label>Profile Name</label>
            <input
              type="text"
              value={profileName}
              onChange={(e) => setProfileName(e.target.value)}
              placeholder="Enter a unique profile name"
              minLength={3}
              maxLength={30}
              disabled={loading}
              autoFocus
            />
            <span className="hint">3-30 characters, will be used for searching</span>
          </div>

          {error && <p className="error-message">{error}</p>}

          <button
            type="submit"
            className="btn-primary"
            disabled={loading || profileName.trim().length < 3}
          >
            {loading ? 'Creating Profile...' : 'Create Profile'}
          </button>
        </form>
      </div>
    </div>
  );
}

export default ProfileSetup;
