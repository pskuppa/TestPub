import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useWallet } from '../contexts/WalletContext';
import { useSocket } from '../contexts/SocketContext';
import * as api from '../services/api';

function Dashboard() {
  const { wallet, profile } = useWallet();
  const { onlineUsers } = useSocket();
  const navigate = useNavigate();

  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [channels, setChannels] = useState([]);
  const [searching, setSearching] = useState(false);
  const [loading, setLoading] = useState(true);

  // Load user's channels
  const loadChannels = useCallback(async () => {
    if (!wallet) return;
    try {
      const response = await api.getUserChannels(wallet.address);
      setChannels(response.channels || []);
    } catch (error) {
      console.error('Error loading channels:', error);
    } finally {
      setLoading(false);
    }
  }, [wallet]);

  useEffect(() => {
    loadChannels();
  }, [loadChannels]);

  // Search for users
  const handleSearch = async (e) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;

    setSearching(true);
    try {
      const response = await api.searchUsers(searchQuery);
      // Filter out current user
      const filtered = response.users.filter(u => u.walletAddress !== wallet.address);
      setSearchResults(filtered);
    } catch (error) {
      console.error('Error searching:', error);
    } finally {
      setSearching(false);
    }
  };

  // Start or open a channel with a user
  const startChannel = async (participantWallet) => {
    try {
      const response = await api.createChannel(wallet.address, participantWallet);
      navigate(`/channel/${response.channelId}`);
    } catch (error) {
      console.error('Error creating channel:', error);
    }
  };

  // Check if user is online (from socket updates or initial load)
  const isUserOnline = (walletAddress) => {
    return onlineUsers[walletAddress] !== undefined
      ? onlineUsers[walletAddress]
      : false;
  };

  return (
    <div className="dashboard">
      <div className="dashboard-sidebar">
        <div className="search-section">
          <h2>Find Users</h2>
          <form onSubmit={handleSearch}>
            <div className="search-input-wrapper">
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search by profile name..."
                className="search-input"
              />
              <button type="submit" className="search-btn" disabled={searching}>
                {searching ? '...' : 'Search'}
              </button>
            </div>
          </form>

          {searchResults.length > 0 && (
            <div className="search-results">
              <h3>Results</h3>
              <ul className="user-list">
                {searchResults.map((user) => (
                  <li key={user.walletAddress} className="user-item">
                    <img src={user.avatar} alt={user.profileName} className="user-avatar" />
                    <div className="user-details">
                      <span className="user-name">{user.profileName}</span>
                      <span className="user-wallet">
                        {user.walletAddress.slice(0, 8)}...{user.walletAddress.slice(-6)}
                      </span>
                    </div>
                    <span className={`status-dot ${isUserOnline(user.walletAddress) ? 'online' : 'offline'}`}></span>
                    <button
                      className="btn-connect"
                      onClick={() => startChannel(user.walletAddress)}
                    >
                      Connect
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>

      <div className="dashboard-main">
        <h2>Your Channels</h2>
        {loading ? (
          <div className="loading">Loading channels...</div>
        ) : channels.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">O</div>
            <h3>No channels yet</h3>
            <p>Search for users and start a conversation to create your first channel.</p>
          </div>
        ) : (
          <ul className="channel-list">
            {channels.map((channel) => (
              <li
                key={channel.id}
                className="channel-item"
                onClick={() => navigate(`/channel/${channel.id}`)}
              >
                {channel.otherParticipant && (
                  <>
                    <img
                      src={channel.otherParticipant.avatar}
                      alt={channel.otherParticipant.profileName}
                      className="channel-avatar"
                    />
                    <div className="channel-info">
                      <span className="channel-name">
                        {channel.otherParticipant.profileName}
                      </span>
                      <span className="channel-preview">
                        {channel.messages.length > 0
                          ? channel.messages[channel.messages.length - 1].message.slice(0, 50)
                          : 'No messages yet'}
                      </span>
                    </div>
                    <span className={`status-dot ${isUserOnline(channel.otherParticipant.walletAddress) ? 'online' : 'offline'}`}></span>
                  </>
                )}
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

export default Dashboard;
