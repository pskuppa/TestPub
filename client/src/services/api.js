const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:3001/api';

async function handleResponse(response) {
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || 'API request failed');
  }
  return data;
}

export async function registerUser(walletAddress, profileName, avatar) {
  const response = await fetch(`${API_URL}/users/register`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ walletAddress, profileName, avatar })
  });
  return handleResponse(response);
}

export async function getUser(walletAddress) {
  const response = await fetch(`${API_URL}/users/${walletAddress}`);
  return handleResponse(response);
}

export async function searchUsers(query) {
  const response = await fetch(`${API_URL}/users/search/${encodeURIComponent(query)}`);
  return handleResponse(response);
}

export async function getAllUsers() {
  const response = await fetch(`${API_URL}/users`);
  return handleResponse(response);
}

export async function createChannel(creatorWallet, participantWallet) {
  const response = await fetch(`${API_URL}/channels`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ creatorWallet, participantWallet })
  });
  return handleResponse(response);
}

export async function getChannel(channelId) {
  const response = await fetch(`${API_URL}/channels/${channelId}`);
  return handleResponse(response);
}

export async function getUserChannels(walletAddress) {
  const response = await fetch(`${API_URL}/users/${walletAddress}/channels`);
  return handleResponse(response);
}
