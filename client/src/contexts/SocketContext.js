import React, { createContext, useContext, useEffect, useState, useCallback } from 'react';
import { io } from 'socket.io-client';
import { useWallet } from './WalletContext';

const SocketContext = createContext(null);

const SOCKET_URL = process.env.REACT_APP_SOCKET_URL || 'http://localhost:3001';

export function SocketProvider({ children }) {
  const [socket, setSocket] = useState(null);
  const [connected, setConnected] = useState(false);
  const [onlineUsers, setOnlineUsers] = useState({});
  const { wallet } = useWallet();

  // Initialize socket connection
  useEffect(() => {
    const newSocket = io(SOCKET_URL, {
      autoConnect: false,
      reconnection: true,
      reconnectionAttempts: 5,
      reconnectionDelay: 1000
    });

    newSocket.on('connect', () => {
      console.log('Socket connected');
      setConnected(true);
    });

    newSocket.on('disconnect', () => {
      console.log('Socket disconnected');
      setConnected(false);
    });

    newSocket.on('user:status', ({ walletAddress, online }) => {
      setOnlineUsers(prev => ({
        ...prev,
        [walletAddress]: online
      }));
    });

    setSocket(newSocket);

    return () => {
      newSocket.close();
    };
  }, []);

  // Connect socket when wallet is available
  useEffect(() => {
    if (socket && wallet) {
      if (!socket.connected) {
        socket.connect();
      }
      socket.emit('user:online', wallet.address);
    }
  }, [socket, wallet]);

  // Join a channel
  const joinChannel = useCallback((channelId) => {
    if (socket && wallet) {
      socket.emit('channel:join', { channelId, walletAddress: wallet.address });
    }
  }, [socket, wallet]);

  // Leave a channel
  const leaveChannel = useCallback((channelId) => {
    if (socket && wallet) {
      socket.emit('channel:leave', { channelId, walletAddress: wallet.address });
    }
  }, [socket, wallet]);

  // Send a chat message
  const sendMessage = useCallback((channelId, message) => {
    if (socket && wallet) {
      socket.emit('chat:message', {
        channelId,
        message,
        senderWallet: wallet.address
      });
    }
  }, [socket, wallet]);

  // WebRTC signaling
  const sendOffer = useCallback((channelId, offer) => {
    if (socket && wallet) {
      socket.emit('webrtc:offer', {
        channelId,
        offer,
        senderWallet: wallet.address
      });
    }
  }, [socket, wallet]);

  const sendAnswer = useCallback((channelId, answer) => {
    if (socket && wallet) {
      socket.emit('webrtc:answer', {
        channelId,
        answer,
        senderWallet: wallet.address
      });
    }
  }, [socket, wallet]);

  const sendIceCandidate = useCallback((channelId, candidate) => {
    if (socket && wallet) {
      socket.emit('webrtc:ice-candidate', {
        channelId,
        candidate,
        senderWallet: wallet.address
      });
    }
  }, [socket, wallet]);

  const toggleAudio = useCallback((channelId, audioEnabled) => {
    if (socket && wallet) {
      socket.emit('audio:toggle', {
        channelId,
        walletAddress: wallet.address,
        audioEnabled
      });
    }
  }, [socket, wallet]);

  const value = {
    socket,
    connected,
    onlineUsers,
    joinChannel,
    leaveChannel,
    sendMessage,
    sendOffer,
    sendAnswer,
    sendIceCandidate,
    toggleAudio
  };

  return (
    <SocketContext.Provider value={value}>
      {children}
    </SocketContext.Provider>
  );
}

export function useSocket() {
  const context = useContext(SocketContext);
  if (!context) {
    throw new Error('useSocket must be used within a SocketProvider');
  }
  return context;
}
