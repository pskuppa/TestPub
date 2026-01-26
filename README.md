# Wallet Chat

A unique wallet-based identity chat application with ambient audio presence. Feel like you're together with the people you chat with through always-on audio channels.

## Features

- **Wallet Identity**: Create or import a crypto wallet as your unique identity
- **Profile System**: Set a searchable profile name linked to your wallet address
- **User Search**: Find other users by their profile name
- **Real-time Chat**: Instant messaging through WebSocket connections
- **Ambient Audio Presence**: WebRTC-powered audio channels that automatically connect when you open a chat, creating the feeling of being present together

## Tech Stack

- **Frontend**: React 18, React Router, ethers.js, Socket.io Client
- **Backend**: Node.js, Express, Socket.io
- **Real-time**: WebSocket for messaging, WebRTC for peer-to-peer audio
- **Wallet**: Client-side wallet generation using ethers.js

## Getting Started

### Prerequisites

- Node.js 18 or higher
- npm or yarn

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd wallet-chat-app
```

2. Install all dependencies:
```bash
npm run install:all
```

Or install separately:
```bash
npm install
cd server && npm install
cd ../client && npm install
```

3. Set up environment variables:

For the server, create `server/.env`:
```
PORT=3001
CLIENT_URL=http://localhost:3000
```

### Running the Application

Start both server and client in development mode:
```bash
npm run dev
```

Or run them separately:
```bash
# Terminal 1 - Server
npm run server

# Terminal 2 - Client
npm run client
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:3001

## Usage

1. **Create or Import Wallet**: On first visit, create a new wallet or import an existing one using a private key or mnemonic phrase

2. **Set Up Profile**: Choose a unique profile name that others can search for

3. **Find Users**: Search for other users by their profile name

4. **Start Chatting**: Click "Connect" to start a channel with another user

5. **Enable Audio**: Click "Start Audio" to enable ambient audio presence - you'll be able to hear each other as if you're in the same room

## Architecture

```
wallet-chat-app/
├── client/                 # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── contexts/       # React contexts (Wallet, Socket)
│   │   ├── hooks/          # Custom hooks (WebRTC)
│   │   ├── services/       # API service
│   │   └── styles/         # CSS styles
│   └── public/
├── server/                 # Node.js backend
│   └── src/
│       └── index.js        # Express server with Socket.io
└── package.json            # Root package with scripts
```

## API Endpoints

### Users
- `POST /api/users/register` - Register or update user profile
- `GET /api/users/:walletAddress` - Get user profile
- `GET /api/users/search/:query` - Search users by profile name
- `GET /api/users` - Get all users

### Channels
- `POST /api/channels` - Create a new channel
- `GET /api/channels/:channelId` - Get channel details
- `GET /api/users/:walletAddress/channels` - Get user's channels

## Socket Events

### Client to Server
- `user:online` - Mark user as online
- `channel:join` - Join a channel room
- `channel:leave` - Leave a channel room
- `chat:message` - Send a chat message
- `webrtc:offer/answer/ice-candidate` - WebRTC signaling
- `audio:toggle` - Toggle audio status

### Server to Client
- `user:status` - User online/offline status
- `channel:user-joined/left` - Channel membership updates
- `chat:message` - New chat message
- `webrtc:offer/answer/ice-candidate` - WebRTC signaling
- `audio:toggle` - Remote audio status

## Security Notes

- Private keys are stored in browser localStorage - for production, consider more secure storage
- All wallet operations happen client-side
- WebRTC connections are peer-to-peer after initial signaling

## License

MIT
