import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { ethers } from 'ethers';
import * as api from '../services/api';

const WalletContext = createContext(null);

const WALLET_STORAGE_KEY = 'wallet_chat_wallet';
const PROFILE_STORAGE_KEY = 'wallet_chat_profile';

export function WalletProvider({ children }) {
  const [wallet, setWallet] = useState(null);
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);

  // Load wallet from localStorage on mount
  useEffect(() => {
    const loadWallet = async () => {
      try {
        const storedWallet = localStorage.getItem(WALLET_STORAGE_KEY);
        const storedProfile = localStorage.getItem(PROFILE_STORAGE_KEY);

        if (storedWallet) {
          const walletData = JSON.parse(storedWallet);
          // Recreate wallet from private key
          const loadedWallet = new ethers.Wallet(walletData.privateKey);
          setWallet({
            address: loadedWallet.address,
            privateKey: walletData.privateKey
          });
        }

        if (storedProfile) {
          setProfile(JSON.parse(storedProfile));
        }
      } catch (error) {
        console.error('Error loading wallet:', error);
        localStorage.removeItem(WALLET_STORAGE_KEY);
        localStorage.removeItem(PROFILE_STORAGE_KEY);
      } finally {
        setLoading(false);
      }
    };

    loadWallet();
  }, []);

  // Create a new wallet
  const createWallet = useCallback(async () => {
    try {
      const newWallet = ethers.Wallet.createRandom();
      const walletData = {
        address: newWallet.address,
        privateKey: newWallet.privateKey
      };

      localStorage.setItem(WALLET_STORAGE_KEY, JSON.stringify(walletData));
      setWallet(walletData);

      return walletData;
    } catch (error) {
      console.error('Error creating wallet:', error);
      throw error;
    }
  }, []);

  // Import wallet from private key
  const importWallet = useCallback(async (privateKey) => {
    try {
      // Validate private key
      const importedWallet = new ethers.Wallet(privateKey);
      const walletData = {
        address: importedWallet.address,
        privateKey: privateKey
      };

      localStorage.setItem(WALLET_STORAGE_KEY, JSON.stringify(walletData));
      setWallet(walletData);

      // Check if profile exists for this wallet
      try {
        const response = await api.getUser(importedWallet.address);
        if (response.profile) {
          setProfile(response.profile);
          localStorage.setItem(PROFILE_STORAGE_KEY, JSON.stringify(response.profile));
        }
      } catch (e) {
        // Profile doesn't exist yet, that's fine
      }

      return walletData;
    } catch (error) {
      console.error('Error importing wallet:', error);
      throw new Error('Invalid private key');
    }
  }, []);

  // Import wallet from mnemonic phrase
  const importFromMnemonic = useCallback(async (mnemonic) => {
    try {
      const importedWallet = ethers.Wallet.fromPhrase(mnemonic.trim());
      const walletData = {
        address: importedWallet.address,
        privateKey: importedWallet.privateKey,
        mnemonic: mnemonic.trim()
      };

      localStorage.setItem(WALLET_STORAGE_KEY, JSON.stringify(walletData));
      setWallet(walletData);

      // Check if profile exists for this wallet
      try {
        const response = await api.getUser(importedWallet.address);
        if (response.profile) {
          setProfile(response.profile);
          localStorage.setItem(PROFILE_STORAGE_KEY, JSON.stringify(response.profile));
        }
      } catch (e) {
        // Profile doesn't exist yet
      }

      return walletData;
    } catch (error) {
      console.error('Error importing from mnemonic:', error);
      throw new Error('Invalid mnemonic phrase');
    }
  }, []);

  // Create/update profile
  const createProfile = useCallback(async (profileName, avatar) => {
    if (!wallet) throw new Error('No wallet connected');

    try {
      const response = await api.registerUser(wallet.address, profileName, avatar);
      const newProfile = response.profile;

      localStorage.setItem(PROFILE_STORAGE_KEY, JSON.stringify(newProfile));
      setProfile(newProfile);

      return newProfile;
    } catch (error) {
      console.error('Error creating profile:', error);
      throw error;
    }
  }, [wallet]);

  // Sign a message (for future authentication features)
  const signMessage = useCallback(async (message) => {
    if (!wallet) throw new Error('No wallet connected');

    try {
      const signer = new ethers.Wallet(wallet.privateKey);
      const signature = await signer.signMessage(message);
      return signature;
    } catch (error) {
      console.error('Error signing message:', error);
      throw error;
    }
  }, [wallet]);

  // Disconnect wallet
  const disconnectWallet = useCallback(() => {
    localStorage.removeItem(WALLET_STORAGE_KEY);
    localStorage.removeItem(PROFILE_STORAGE_KEY);
    setWallet(null);
    setProfile(null);
  }, []);

  const value = {
    wallet,
    profile,
    loading,
    createWallet,
    importWallet,
    importFromMnemonic,
    createProfile,
    signMessage,
    disconnectWallet
  };

  return (
    <WalletContext.Provider value={value}>
      {children}
    </WalletContext.Provider>
  );
}

export function useWallet() {
  const context = useContext(WalletContext);
  if (!context) {
    throw new Error('useWallet must be used within a WalletProvider');
  }
  return context;
}
