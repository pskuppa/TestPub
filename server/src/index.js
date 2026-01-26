const express = require('express');
const { createServer } = require('http');
const { Server } = require('socket.io');
const cors = require('cors');
const { v4: uuidv4 } = require('uuid');
require('dotenv').config();

const app = express();
const httpServer = createServer(app);
const io = new Server(httpServer, {
  cors: {
    origin: process.env.CLIENT_URL || 'http://localhost:3000',
    methods: ['GET', 'POST']
  }
});

app.use(cors());
app.use(express.json());

// In-memory storage (replace with database in production)
const users = new Map(); // walletAddress -> { profile, socketId, online }
const channels = new Map(); // channelId -> { participants, messages, audioActive }
const socketToWallet = new Map(); // socketId -> walletAddress

// REST API Routes

// Register or update user profile
app.post('/api/users/register', (req, res) => {
  const { walletAddress, profileName, avatar } = req.body;

  if (!walletAddress || !profileName) {
    return res.status(400).json({ error: 'Wallet address and profile name required' });
  }

  // Check if profile name is already taken by another wallet
  for (const [addr, user] of users.entries()) {
    if (user.profile.profileName.toLowerCase() === profileName.toLowerCase() && addr !== walletAddress) {
      return res.status(409).json({ error: 'Profile name already taken' });
    }
  }

  const existingUser = users.get(walletAddress);
  users.set(walletAddress, {
    profile: {
      walletAddress,
      profileName,
      avatar: avatar || `https://api.dicebear.com/7.x/identicon/svg?seed=${walletAddress}`,
      createdAt: existingUser?.profile?.createdAt || new Date().toISOString()
    },
    socketId: existingUser?.socketId || null,
    online: existingUser?.online || false
  });

  res.json({ success: true, profile: users.get(walletAddress).profile });
});

// Get user profile by wallet address
app.get('/api/users/:walletAddress', (req, res) => {
  const user = users.get(req.params.walletAddress);
  if (!user) {
    return res.status(404).json({ error: 'User not found' });
  }
  res.json({ profile: user.profile, online: user.online });
});

// Search users by profile name
app.get('/api/users/search/:query', (req, res) => {
  const query = req.params.query.toLowerCase();
  const results = [];

  for (const [address, user] of users.entries()) {
    if (user.profile.profileName.toLowerCase().includes(query)) {
      results.push({
        ...user.profile,
        online: user.online
      });
    }
  }

  res.json({ users: results });
});

// Get all online users
app.get('/api/users', (req, res) => {
  const allUsers = [];
  for (const [address, user] of users.entries()) {
    allUsers.push({
      ...user.profile,
      online: user.online
    });
  }
  res.json({ users: allUsers });
});

// Create a new channel
app.post('/api/channels', (req, res) => {
  const { creatorWallet, participantWallet } = req.body;

  if (!creatorWallet || !participantWallet) {
    return res.status(400).json({ error: 'Both wallet addresses required' });
  }

  // Check if channel already exists between these users
  for (const [channelId, channel] of channels.entries()) {
    if (channel.participants.includes(creatorWallet) &&
        channel.participants.includes(participantWallet)) {
      return res.json({ channelId, channel });
    }
  }

  const channelId = uuidv4();
  const channel = {
    id: channelId,
    participants: [creatorWallet, participantWallet],
    messages: [],
    audioActive: false,
    createdAt: new Date().toISOString()
  };

  channels.set(channelId, channel);
  res.json({ channelId, channel });
});

// Get channel by ID
app.get('/api/channels/:channelId', (req, res) => {
  const channel = channels.get(req.params.channelId);
  if (!channel) {
    return res.status(404).json({ error: 'Channel not found' });
  }
  res.json({ channel });
});

// Get all channels for a user
app.get('/api/users/:walletAddress/channels', (req, res) => {
  const userChannels = [];
  for (const [channelId, channel] of channels.entries()) {
    if (channel.participants.includes(req.params.walletAddress)) {
      // Get other participant's profile
      const otherWallet = channel.participants.find(p => p !== req.params.walletAddress);
      const otherUser = users.get(otherWallet);
      userChannels.push({
        ...channel,
        otherParticipant: otherUser ? { ...otherUser.profile, online: otherUser.online } : null
      });
    }
  }
  res.json({ channels: userChannels });
});

// Socket.io for real-time communication
io.on('connection', (socket) => {
  console.log('User connected:', socket.id);

  // User comes online
  socket.on('user:online', (walletAddress) => {
    socketToWallet.set(socket.id, walletAddress);
    const user = users.get(walletAddress);
    if (user) {
      user.socketId = socket.id;
      user.online = true;
      users.set(walletAddress, user);

      // Notify all users about online status
      io.emit('user:status', { walletAddress, online: true });
    }
  });

  // Join a channel room
  socket.on('channel:join', ({ channelId, walletAddress }) => {
    socket.join(channelId);
    console.log(`${walletAddress} joined channel ${channelId}`);

    // Notify other participants
    socket.to(channelId).emit('channel:user-joined', { channelId, walletAddress });
  });

  // Leave a channel room
  socket.on('channel:leave', ({ channelId, walletAddress }) => {
    socket.leave(channelId);
    console.log(`${walletAddress} left channel ${channelId}`);

    socket.to(channelId).emit('channel:user-left', { channelId, walletAddress });
  });

  // Send a chat message
  socket.on('chat:message', ({ channelId, message, senderWallet }) => {
    const channel = channels.get(channelId);
    if (channel) {
      const chatMessage = {
        id: uuidv4(),
        channelId,
        senderWallet,
        message,
        timestamp: new Date().toISOString()
      };
      channel.messages.push(chatMessage);
      channels.set(channelId, channel);

      // Broadcast to all in channel
      io.to(channelId).emit('chat:message', chatMessage);
    }
  });

  // WebRTC Signaling for audio
  socket.on('webrtc:offer', ({ channelId, offer, senderWallet }) => {
    socket.to(channelId).emit('webrtc:offer', { offer, senderWallet });
  });

  socket.on('webrtc:answer', ({ channelId, answer, senderWallet }) => {
    socket.to(channelId).emit('webrtc:answer', { answer, senderWallet });
  });

  socket.on('webrtc:ice-candidate', ({ channelId, candidate, senderWallet }) => {
    socket.to(channelId).emit('webrtc:ice-candidate', { candidate, senderWallet });
  });

  socket.on('audio:toggle', ({ channelId, walletAddress, audioEnabled }) => {
    socket.to(channelId).emit('audio:toggle', { walletAddress, audioEnabled });
  });

  // Handle disconnect
  socket.on('disconnect', () => {
    const walletAddress = socketToWallet.get(socket.id);
    if (walletAddress) {
      const user = users.get(walletAddress);
      if (user) {
        user.online = false;
        user.socketId = null;
        users.set(walletAddress, user);

        // Notify all users about offline status
        io.emit('user:status', { walletAddress, online: false });
      }
      socketToWallet.delete(socket.id);
    }
    console.log('User disconnected:', socket.id);
  });
});

const PORT = process.env.PORT || 3001;
httpServer.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
