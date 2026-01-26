import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useWallet } from '../contexts/WalletContext';
import { useSocket } from '../contexts/SocketContext';
import { useWebRTC } from '../hooks/useWebRTC';
import * as api from '../services/api';

function Channel() {
  const { channelId } = useParams();
  const navigate = useNavigate();
  const { wallet, profile } = useWallet();
  const { socket, joinChannel, leaveChannel, sendMessage, onlineUsers } = useSocket();
  const {
    isAudioEnabled,
    isConnected,
    remoteAudioEnabled,
    connectionState,
    remoteAudioRef,
    startAudio,
    stopAudio,
    toggleMute
  } = useWebRTC(channelId);

  const [channel, setChannel] = useState(null);
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const [otherUser, setOtherUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const messagesEndRef = useRef(null);

  // Scroll to bottom of messages
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Load channel data
  const loadChannel = useCallback(async () => {
    try {
      const response = await api.getChannel(channelId);
      setChannel(response.channel);
      setMessages(response.channel.messages || []);

      // Get other participant's info
      const otherWallet = response.channel.participants.find(p => p !== wallet.address);
      if (otherWallet) {
        const userResponse = await api.getUser(otherWallet);
        setOtherUser(userResponse);
      }
    } catch (error) {
      console.error('Error loading channel:', error);
      navigate('/dashboard');
    } finally {
      setLoading(false);
    }
  }, [channelId, wallet, navigate]);

  useEffect(() => {
    loadChannel();
  }, [loadChannel]);

  // Join channel room on mount
  useEffect(() => {
    if (channelId && wallet) {
      joinChannel(channelId);
    }

    return () => {
      if (channelId && wallet) {
        leaveChannel(channelId);
      }
    };
  }, [channelId, wallet, joinChannel, leaveChannel]);

  // Listen for new messages
  useEffect(() => {
    if (!socket) return;

    const handleNewMessage = (message) => {
      if (message.channelId === channelId) {
        setMessages(prev => [...prev, message]);
      }
    };

    const handleUserJoined = ({ walletAddress }) => {
      console.log('User joined channel:', walletAddress);
      // Auto-start audio when other user joins
      if (walletAddress !== wallet.address && !isAudioEnabled) {
        // Optionally auto-start audio
      }
    };

    socket.on('chat:message', handleNewMessage);
    socket.on('channel:user-joined', handleUserJoined);

    return () => {
      socket.off('chat:message', handleNewMessage);
      socket.off('channel:user-joined', handleUserJoined);
    };
  }, [socket, channelId, wallet, isAudioEnabled]);

  // Send message
  const handleSendMessage = (e) => {
    e.preventDefault();
    if (!newMessage.trim()) return;

    sendMessage(channelId, newMessage.trim());
    setNewMessage('');
  };

  // Check if other user is online
  const isOtherUserOnline = () => {
    if (!otherUser) return false;
    return onlineUsers[otherUser.profile?.walletAddress] !== undefined
      ? onlineUsers[otherUser.profile?.walletAddress]
      : otherUser.online;
  };

  if (loading) {
    return (
      <div className="channel-loading">
        <div className="loading-spinner"></div>
        <p>Loading channel...</p>
      </div>
    );
  }

  return (
    <div className="channel-container">
      {/* Hidden audio element for remote stream */}
      <audio ref={remoteAudioRef} autoPlay playsInline />

      {/* Channel Header */}
      <div className="channel-header">
        <button className="back-btn" onClick={() => navigate('/dashboard')}>
          &larr; Back
        </button>

        {otherUser && (
          <div className="channel-user-info">
            <img
              src={otherUser.profile?.avatar}
              alt={otherUser.profile?.profileName}
              className="channel-avatar"
            />
            <div className="channel-user-details">
              <span className="channel-user-name">{otherUser.profile?.profileName}</span>
              <span className={`channel-user-status ${isOtherUserOnline() ? 'online' : 'offline'}`}>
                {isOtherUserOnline() ? 'Online' : 'Offline'}
              </span>
            </div>
          </div>
        )}

        {/* Audio Controls */}
        <div className="audio-controls">
          <div className="audio-status">
            {isConnected && (
              <span className="audio-connected">
                Audio Connected
              </span>
            )}
            {remoteAudioEnabled && (
              <span className="remote-audio-active">
                {otherUser?.profile?.profileName} is speaking
              </span>
            )}
          </div>

          {!isAudioEnabled ? (
            <button className="btn-audio start" onClick={startAudio}>
              Start Audio
            </button>
          ) : (
            <div className="audio-buttons">
              <button
                className={`btn-audio ${isAudioEnabled ? 'mute' : 'unmute'}`}
                onClick={toggleMute}
              >
                {isAudioEnabled ? 'Mute' : 'Unmute'}
              </button>
              <button className="btn-audio stop" onClick={stopAudio}>
                End Audio
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Audio Presence Indicator */}
      {isConnected && (
        <div className="ambient-presence">
          <div className={`presence-indicator ${remoteAudioEnabled ? 'active' : ''}`}>
            <div className="presence-wave"></div>
            <div className="presence-wave"></div>
            <div className="presence-wave"></div>
          </div>
          <span>Ambient audio active - feel present together</span>
        </div>
      )}

      {/* Messages */}
      <div className="messages-container">
        {messages.length === 0 ? (
          <div className="no-messages">
            <p>No messages yet. Start the conversation!</p>
            <p className="hint">Click "Start Audio" to enable ambient presence</p>
          </div>
        ) : (
          <div className="messages-list">
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`message ${msg.senderWallet === wallet.address ? 'sent' : 'received'}`}
              >
                <div className="message-content">{msg.message}</div>
                <div className="message-time">
                  {new Date(msg.timestamp).toLocaleTimeString([], {
                    hour: '2-digit',
                    minute: '2-digit'
                  })}
                </div>
              </div>
            ))}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Message Input */}
      <form className="message-form" onSubmit={handleSendMessage}>
        <input
          type="text"
          value={newMessage}
          onChange={(e) => setNewMessage(e.target.value)}
          placeholder="Type a message..."
          className="message-input"
        />
        <button type="submit" className="btn-send" disabled={!newMessage.trim()}>
          Send
        </button>
      </form>
    </div>
  );
}

export default Channel;
