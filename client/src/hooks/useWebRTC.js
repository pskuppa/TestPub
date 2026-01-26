import { useState, useRef, useCallback, useEffect } from 'react';
import { useSocket } from '../contexts/SocketContext';

const ICE_SERVERS = {
  iceServers: [
    { urls: 'stun:stun.l.google.com:19302' },
    { urls: 'stun:stun1.l.google.com:19302' }
  ]
};

export function useWebRTC(channelId) {
  const { socket, sendOffer, sendAnswer, sendIceCandidate, toggleAudio } = useSocket();
  const [isAudioEnabled, setIsAudioEnabled] = useState(false);
  const [isConnected, setIsConnected] = useState(false);
  const [remoteAudioEnabled, setRemoteAudioEnabled] = useState(false);
  const [connectionState, setConnectionState] = useState('new');

  const peerConnectionRef = useRef(null);
  const localStreamRef = useRef(null);
  const remoteAudioRef = useRef(null);
  const pendingCandidatesRef = useRef([]);

  // Create peer connection
  const createPeerConnection = useCallback(() => {
    if (peerConnectionRef.current) {
      return peerConnectionRef.current;
    }

    const pc = new RTCPeerConnection(ICE_SERVERS);

    pc.onicecandidate = (event) => {
      if (event.candidate) {
        sendIceCandidate(channelId, event.candidate);
      }
    };

    pc.ontrack = (event) => {
      console.log('Remote track received');
      if (remoteAudioRef.current) {
        remoteAudioRef.current.srcObject = event.streams[0];
      }
      setIsConnected(true);
    };

    pc.onconnectionstatechange = () => {
      setConnectionState(pc.connectionState);
      if (pc.connectionState === 'connected') {
        setIsConnected(true);
      } else if (pc.connectionState === 'disconnected' || pc.connectionState === 'failed') {
        setIsConnected(false);
      }
    };

    pc.oniceconnectionstatechange = () => {
      console.log('ICE connection state:', pc.iceConnectionState);
    };

    peerConnectionRef.current = pc;
    return pc;
  }, [channelId, sendIceCandidate]);

  // Get local audio stream
  const getLocalStream = useCallback(async () => {
    if (localStreamRef.current) {
      return localStreamRef.current;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true
        },
        video: false
      });
      localStreamRef.current = stream;
      return stream;
    } catch (error) {
      console.error('Error getting local stream:', error);
      throw error;
    }
  }, []);

  // Start audio call (initiator)
  const startAudio = useCallback(async () => {
    try {
      const pc = createPeerConnection();
      const stream = await getLocalStream();

      stream.getTracks().forEach(track => {
        pc.addTrack(track, stream);
      });

      const offer = await pc.createOffer();
      await pc.setLocalDescription(offer);

      sendOffer(channelId, offer);
      setIsAudioEnabled(true);
      toggleAudio(channelId, true);
    } catch (error) {
      console.error('Error starting audio:', error);
    }
  }, [channelId, createPeerConnection, getLocalStream, sendOffer, toggleAudio]);

  // Handle incoming offer
  const handleOffer = useCallback(async (offer) => {
    try {
      const pc = createPeerConnection();

      // Get local stream first if not already available
      const stream = await getLocalStream();
      stream.getTracks().forEach(track => {
        pc.addTrack(track, stream);
      });

      await pc.setRemoteDescription(new RTCSessionDescription(offer));

      // Process any pending ICE candidates
      for (const candidate of pendingCandidatesRef.current) {
        await pc.addIceCandidate(new RTCIceCandidate(candidate));
      }
      pendingCandidatesRef.current = [];

      const answer = await pc.createAnswer();
      await pc.setLocalDescription(answer);

      sendAnswer(channelId, answer);
      setIsAudioEnabled(true);
      toggleAudio(channelId, true);
    } catch (error) {
      console.error('Error handling offer:', error);
    }
  }, [channelId, createPeerConnection, getLocalStream, sendAnswer, toggleAudio]);

  // Handle incoming answer
  const handleAnswer = useCallback(async (answer) => {
    try {
      const pc = peerConnectionRef.current;
      if (pc && pc.signalingState !== 'stable') {
        await pc.setRemoteDescription(new RTCSessionDescription(answer));

        // Process any pending ICE candidates
        for (const candidate of pendingCandidatesRef.current) {
          await pc.addIceCandidate(new RTCIceCandidate(candidate));
        }
        pendingCandidatesRef.current = [];
      }
    } catch (error) {
      console.error('Error handling answer:', error);
    }
  }, []);

  // Handle incoming ICE candidate
  const handleIceCandidate = useCallback(async (candidate) => {
    try {
      const pc = peerConnectionRef.current;
      if (pc && pc.remoteDescription) {
        await pc.addIceCandidate(new RTCIceCandidate(candidate));
      } else {
        // Queue the candidate if remote description is not set yet
        pendingCandidatesRef.current.push(candidate);
      }
    } catch (error) {
      console.error('Error handling ICE candidate:', error);
    }
  }, []);

  // Toggle mute
  const toggleMute = useCallback(() => {
    if (localStreamRef.current) {
      const audioTrack = localStreamRef.current.getAudioTracks()[0];
      if (audioTrack) {
        audioTrack.enabled = !audioTrack.enabled;
        setIsAudioEnabled(audioTrack.enabled);
        toggleAudio(channelId, audioTrack.enabled);
      }
    }
  }, [channelId, toggleAudio]);

  // Stop audio
  const stopAudio = useCallback(() => {
    if (localStreamRef.current) {
      localStreamRef.current.getTracks().forEach(track => track.stop());
      localStreamRef.current = null;
    }

    if (peerConnectionRef.current) {
      peerConnectionRef.current.close();
      peerConnectionRef.current = null;
    }

    setIsAudioEnabled(false);
    setIsConnected(false);
    toggleAudio(channelId, false);
  }, [channelId, toggleAudio]);

  // Socket event listeners
  useEffect(() => {
    if (!socket) return;

    const handleRemoteOffer = ({ offer, senderWallet }) => {
      console.log('Received offer from:', senderWallet);
      handleOffer(offer);
    };

    const handleRemoteAnswer = ({ answer, senderWallet }) => {
      console.log('Received answer from:', senderWallet);
      handleAnswer(answer);
    };

    const handleRemoteIceCandidate = ({ candidate, senderWallet }) => {
      console.log('Received ICE candidate from:', senderWallet);
      handleIceCandidate(candidate);
    };

    const handleRemoteAudioToggle = ({ walletAddress, audioEnabled }) => {
      setRemoteAudioEnabled(audioEnabled);
    };

    socket.on('webrtc:offer', handleRemoteOffer);
    socket.on('webrtc:answer', handleRemoteAnswer);
    socket.on('webrtc:ice-candidate', handleRemoteIceCandidate);
    socket.on('audio:toggle', handleRemoteAudioToggle);

    return () => {
      socket.off('webrtc:offer', handleRemoteOffer);
      socket.off('webrtc:answer', handleRemoteAnswer);
      socket.off('webrtc:ice-candidate', handleRemoteIceCandidate);
      socket.off('audio:toggle', handleRemoteAudioToggle);
    };
  }, [socket, handleOffer, handleAnswer, handleIceCandidate]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      stopAudio();
    };
  }, [stopAudio]);

  return {
    isAudioEnabled,
    isConnected,
    remoteAudioEnabled,
    connectionState,
    remoteAudioRef,
    startAudio,
    stopAudio,
    toggleMute
  };
}
