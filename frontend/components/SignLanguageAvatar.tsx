import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, Animated } from 'react-native';
import { Play, Pause, RotateCcw, Volume2 } from 'lucide-react-native';

interface SignLanguageAvatarProps {
  text: string;
  isPlaying: boolean;
  onPlayStateChange: (playing: boolean) => void;
  style?: any;
}

export default function SignLanguageAvatar({ 
  text, 
  isPlaying, 
  onPlayStateChange, 
  style 
}: SignLanguageAvatarProps) {
  const [animationProgress] = useState(new Animated.Value(0));
  const [currentGesture, setCurrentGesture] = useState('');

  useEffect(() => {
    if (isPlaying && text) {
      startSignAnimation();
    } else {
      stopSignAnimation();
    }
  }, [isPlaying, text]);

  const startSignAnimation = () => {
    // Simulate sign language animation based on text
    const words = text.split(' ');
    let wordIndex = 0;

    const animateNextWord = () => {
      if (wordIndex < words.length && isPlaying) {
        setCurrentGesture(words[wordIndex]);
        
        Animated.sequence([
          Animated.timing(animationProgress, {
            toValue: 1,
            duration: 800,
            useNativeDriver: false,
          }),
          Animated.timing(animationProgress, {
            toValue: 0,
            duration: 200,
            useNativeDriver: false,
          }),
        ]).start(() => {
          wordIndex++;
          if (wordIndex < words.length) {
            setTimeout(animateNextWord, 300);
          } else {
            onPlayStateChange(false);
          }
        });
      }
    };

    animateNextWord();
  };

  const stopSignAnimation = () => {
    animationProgress.stopAnimation();
    animationProgress.setValue(0);
    setCurrentGesture('');
  };

  const resetAnimation = () => {
    stopSignAnimation();
    onPlayStateChange(false);
  };

  return (
    <View style={[styles.container, style]}>
      <View style={styles.avatarContainer}>
        <View style={styles.avatar}>
          <Animated.View 
            style={[
              styles.avatarBody,
              {
                transform: [{
                  scale: animationProgress.interpolate({
                    inputRange: [0, 1],
                    outputRange: [1, 1.1],
                  })
                }]
              }
            ]}
          >
            <View style={styles.avatarHead} />
            <View style={styles.avatarTorso} />
            <Animated.View 
              style={[
                styles.avatarArm,
                styles.leftArm,
                {
                  transform: [{
                    rotate: animationProgress.interpolate({
                      inputRange: [0, 1],
                      outputRange: ['0deg', '45deg'],
                    })
                  }]
                }
              ]} 
            />
            <Animated.View 
              style={[
                styles.avatarArm,
                styles.rightArm,
                {
                  transform: [{
                    rotate: animationProgress.interpolate({
                      inputRange: [0, 1],
                      outputRange: ['0deg', '-45deg'],
                    })
                  }]
                }
              ]} 
            />
          </Animated.View>
        </View>
        
        {currentGesture && (
          <View style={styles.gestureIndicator}>
            <Text style={styles.gestureText}>"{currentGesture}"</Text>
          </View>
        )}
      </View>

      <View style={styles.controls}>
        <TouchableOpacity
          style={styles.controlButton}
          onPress={() => onPlayStateChange(!isPlaying)}
          disabled={!text}
        >
          {isPlaying ? (
            <Pause size={20} color="#FFFFFF" />
          ) : (
            <Play size={20} color="#FFFFFF" />
          )}
        </TouchableOpacity>

        <TouchableOpacity
          style={styles.controlButton}
          onPress={resetAnimation}
        >
          <RotateCcw size={20} color="#FFFFFF" />
        </TouchableOpacity>

        <TouchableOpacity
          style={styles.controlButton}
          onPress={() => {/* Add TTS functionality */}}
        >
          <Volume2 size={20} color="#FFFFFF" />
        </TouchableOpacity>
      </View>

      <View style={styles.textDisplay}>
        <Text style={styles.textLabel}>Converting to Sign:</Text>
        <Text style={styles.textContent} numberOfLines={3}>
          {text || 'Enter text to convert to sign language'}
        </Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    backgroundColor: '#1F2937',
    borderRadius: 16,
    padding: 20,
    alignItems: 'center',
  },
  avatarContainer: {
    alignItems: 'center',
    marginBottom: 20,
  },
  avatar: {
    width: 120,
    height: 160,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#374151',
    borderRadius: 12,
    marginBottom: 12,
  },
  avatarBody: {
    alignItems: 'center',
  },
  avatarHead: {
    width: 30,
    height: 30,
    borderRadius: 15,
    backgroundColor: '#F3F4F6',
    marginBottom: 8,
  },
  avatarTorso: {
    width: 20,
    height: 40,
    backgroundColor: '#4F46E5',
    borderRadius: 10,
    marginBottom: 8,
  },
  avatarArm: {
    position: 'absolute',
    width: 4,
    height: 25,
    backgroundColor: '#F3F4F6',
    borderRadius: 2,
  },
  leftArm: {
    left: -12,
    top: 38,
    transformOrigin: 'top',
  },
  rightArm: {
    right: -12,
    top: 38,
    transformOrigin: 'top',
  },
  gestureIndicator: {
    backgroundColor: 'rgba(79, 70, 229, 0.2)',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 8,
  },
  gestureText: {
    color: '#A5B4FC',
    fontSize: 12,
    fontWeight: '500',
  },
  controls: {
    flexDirection: 'row',
    gap: 12,
    marginBottom: 16,
  },
  controlButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: '#4F46E5',
    justifyContent: 'center',
    alignItems: 'center',
  },
  textDisplay: {
    width: '100%',
    backgroundColor: 'rgba(55, 65, 81, 0.5)',
    padding: 12,
    borderRadius: 8,
  },
  textLabel: {
    fontSize: 10,
    color: '#9CA3AF',
    marginBottom: 4,
    textTransform: 'uppercase',
    letterSpacing: 0.5,
  },
  textContent: {
    fontSize: 14,
    color: '#E5E7EB',
    lineHeight: 20,
  },
});
