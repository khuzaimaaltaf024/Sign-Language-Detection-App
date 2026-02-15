import { View, Text, StyleSheet, FlatList, TouchableOpacity, TextInput, Modal, ScrollView } from 'react-native';
import { useState, useEffect } from 'react';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Plus, Search, X, Library, Sparkles, Play, Brain } from 'lucide-react-native';
import { supabase } from '@/lib/supabase';
import { useAuth } from '@/contexts/AuthContext';
import SignLanguageAvatar from '@/components/SignLanguageAvatar';

interface Phrase {
  id: string;
  phrase_text: string;
  category: 'greeting' | 'question' | 'emergency' | 'custom';
  usage_count: number;
}

const categoryColors: Record<string, string> = {
  greeting: '#10B981',
  question: '#3B82F6',
  emergency: '#EF4444',
  custom: '#8B5CF6',
};

const categoryLabels: Record<string, string> = {
  greeting: 'Greeting',
  question: 'Question',
  emergency: 'Emergency',
  custom: 'Custom',
};

export default function PhrasesScreen() {
  const [phrases, setPhrases] = useState<Phrase[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);
  const [isAddModalVisible, setIsAddModalVisible] = useState(false);
  const [newPhrase, setNewPhrase] = useState('');
  const [newCategory, setNewCategory] = useState<'greeting' | 'question' | 'emergency' | 'custom'>('custom');
  const [selectedPhrase, setSelectedPhrase] = useState<string>('');
  const [isAvatarPlaying, setIsAvatarPlaying] = useState(false);
  const [aiSuggestions, setAiSuggestions] = useState<string[]>([]);
  const [isLoadingSuggestions, setIsLoadingSuggestions] = useState(false);
  const { user } = useAuth();

  useEffect(() => {
    if (user) {
      loadPhrases();
    }
  }, [user]);

  const loadPhrases = async () => {
    // Handle demo mode
    if (!supabase) {
      const mockPhrases: Phrase[] = [
        { id: '1', phrase_text: 'Hello, how are you?', category: 'greeting', usage_count: 5 },
        { id: '2', phrase_text: 'Where is the nearest hospital?', category: 'emergency', usage_count: 2 },
        { id: '3', phrase_text: 'What time is it?', category: 'question', usage_count: 8 },
        { id: '4', phrase_text: 'Nice to meet you', category: 'greeting', usage_count: 3 },
      ];
      setPhrases(mockPhrases);
      return;
    }

    const { data, error } = await supabase
      .from('phrases')
      .select('*')
      .eq('user_id', user?.id)
      .order('usage_count', { ascending: false });

    if (data) {
      setPhrases(data);
    }
  };

  const addPhrase = async () => {
    if (!newPhrase.trim()) return;

    // Handle demo mode
    if (!supabase) {
      const newMockPhrase: Phrase = {
        id: Math.random().toString(),
        phrase_text: newPhrase,
        category: newCategory,
        usage_count: 0,
      };
      setPhrases([newMockPhrase, ...phrases]);
      setNewPhrase('');
      setIsAddModalVisible(false);
      return;
    }

    const { error } = await supabase
      .from('phrases')
      .insert([
        {
          user_id: user?.id,
          phrase_text: newPhrase,
          category: newCategory,
        },
      ]);

    if (!error) {
      setNewPhrase('');
      setIsAddModalVisible(false);
      loadPhrases();
    }
  };

  const deletePhrase = async (id: string) => {
    // Handle demo mode
    if (!supabase) {
      setPhrases(phrases.filter(p => p.id !== id));
      return;
    }

    const { error } = await supabase
      .from('phrases')
      .delete()
      .eq('id', id);

    if (!error) {
      loadPhrases();
    }
  };

  const incrementUsage = async (id: string, currentCount: number) => {
    // Handle demo mode
    if (!supabase) {
      setPhrases(phrases.map(p =>
        p.id === id ? { ...p, usage_count: currentCount + 1 } : p
      ));
      return;
    }

    const { error } = await supabase
      .from('phrases')
      .update({ usage_count: currentCount + 1, last_used_at: new Date().toISOString() })
      .eq('id', id);

    if (!error) {
      loadPhrases();
    }
  };

  const generateAISuggestions = async (context: string = '') => {
    setIsLoadingSuggestions(true);
    try {
      // Simulate AI-powered context-aware suggestions
      // In a real implementation, this would call your AI service
      const contextSuggestions = {
        greeting: ['Hello, how are you?', 'Good morning!', 'Nice to meet you', 'Have a great day!'],
        question: ['What time is it?', 'Where is the bathroom?', 'Can you help me?', 'How much does this cost?'],
        emergency: ['I need help', 'Call 911', 'Where is the hospital?', 'This is urgent'],
        general: ['Thank you', 'Please', 'Excuse me', 'I understand', 'Can you repeat that?']
      };

      const suggestions = context ? contextSuggestions[context as keyof typeof contextSuggestions] || contextSuggestions.general : contextSuggestions.general;

      // Filter out phrases that already exist
      const existingPhrases = phrases.map(p => p.phrase_text.toLowerCase());
      const newSuggestions = suggestions.filter(s => !existingPhrases.includes(s.toLowerCase()));

      setAiSuggestions(newSuggestions.slice(0, 4));
    } catch (error) {
      console.error('Error generating suggestions:', error);
    } finally {
      setIsLoadingSuggestions(false);
    }
  };

  const addSuggestedPhrase = async (phraseText: string) => {
    // Handle demo mode
    if (!supabase) {
      const newMockPhrase: Phrase = {
        id: Math.random().toString(),
        phrase_text: phraseText,
        category: 'custom',
        usage_count: 0,
      };
      setPhrases([newMockPhrase, ...phrases]);
      setAiSuggestions(prev => prev.filter(s => s !== phraseText));
      return;
    }

    const { error } = await supabase
      .from('phrases')
      .insert([{
        user_id: user?.id,
        phrase_text: phraseText,
        category: 'custom',
      }]);

    if (!error) {
      loadPhrases();
      setAiSuggestions(prev => prev.filter(s => s !== phraseText));
    }
  };

  const filteredPhrases = phrases.filter(phrase => {
    const matchesSearch = phrase.phrase_text.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesCategory = !selectedCategory || phrase.category === selectedCategory;
    return matchesSearch && matchesCategory;
  });

  const renderPhrase = ({ item }: { item: Phrase }) => (
    <TouchableOpacity
      style={styles.phraseCard}
      onPress={() => {
        incrementUsage(item.id, item.usage_count);
        setSelectedPhrase(item.phrase_text);
      }}
      onLongPress={() => deletePhrase(item.id)}
    >
      <View style={styles.phraseHeader}>
        <View style={[styles.categoryBadge, { backgroundColor: categoryColors[item.category] + '20' }]}>
          <Text style={[styles.categoryText, { color: categoryColors[item.category] }]}>
            {categoryLabels[item.category]}
          </Text>
        </View>
        <View style={styles.phraseActions}>
          <TouchableOpacity
            style={styles.playButton}
            onPress={() => {
              setSelectedPhrase(item.phrase_text);
              setIsAvatarPlaying(true);
            }}
          >
            <Play size={16} color="#4F46E5" />
          </TouchableOpacity>
          <Text style={styles.usageCount}>{item.usage_count} uses</Text>
        </View>
      </View>
      <Text style={styles.phraseText}>{item.phrase_text}</Text>
    </TouchableOpacity>
  );

  return (
    <SafeAreaView style={styles.container} edges={['top']}>
      <View style={styles.header}>
        <Text style={styles.title}>Smart Phrases</Text>
        <TouchableOpacity
          style={styles.addButton}
          onPress={() => setIsAddModalVisible(true)}
        >
          <Plus size={24} color="#4F46E5" strokeWidth={2} />
        </TouchableOpacity>
      </View>

      <View style={styles.searchContainer}>
        <Search size={20} color="#9CA3AF" strokeWidth={2} />
        <TextInput
          style={styles.searchInput}
          placeholder="Search phrases"
          value={searchQuery}
          onChangeText={setSearchQuery}
          placeholderTextColor="#9CA3AF"
        />
      </View>

      <View style={styles.categoryFilters}>
        <TouchableOpacity
          style={[styles.filterChip, !selectedCategory && styles.filterChipActive]}
          onPress={() => setSelectedCategory(null)}
        >
          <Text style={[styles.filterText, !selectedCategory && styles.filterTextActive]}>
            All
          </Text>
        </TouchableOpacity>
        {Object.entries(categoryLabels).map(([key, label]) => (
          <TouchableOpacity
            key={key}
            style={[styles.filterChip, selectedCategory === key && styles.filterChipActive]}
            onPress={() => setSelectedCategory(selectedCategory === key ? null : key)}
          >
            <Text style={[styles.filterText, selectedCategory === key && styles.filterTextActive]}>
              {label}
            </Text>
          </TouchableOpacity>
        ))}
      </View>

      {/* AI Suggestions Section */}
      <View style={styles.aiSection}>
        <View style={styles.aiHeader}>
          <View style={styles.aiTitleContainer}>
            <Brain size={20} color="#8B5CF6" />
            <Text style={styles.aiTitle}>AI Suggestions</Text>
          </View>
          <TouchableOpacity
            style={styles.generateButton}
            onPress={() => generateAISuggestions(selectedCategory || '')}
            disabled={isLoadingSuggestions}
          >
            <Sparkles size={16} color="#FFFFFF" />
            <Text style={styles.generateButtonText}>
              {isLoadingSuggestions ? 'Loading...' : 'Generate'}
            </Text>
          </TouchableOpacity>
        </View>

        {aiSuggestions.length > 0 && (
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.suggestionsScroll}>
            {aiSuggestions.map((suggestion, index) => (
              <TouchableOpacity
                key={index}
                style={styles.suggestionCard}
                onPress={() => addSuggestedPhrase(suggestion)}
              >
                <Text style={styles.suggestionText}>{suggestion}</Text>
                <Plus size={16} color="#8B5CF6" />
              </TouchableOpacity>
            ))}
          </ScrollView>
        )}
      </View>

      {/* 3D Avatar Section */}
      {selectedPhrase && (
        <View style={styles.avatarSection}>
          <SignLanguageAvatar
            text={selectedPhrase}
            isPlaying={isAvatarPlaying}
            onPlayStateChange={setIsAvatarPlaying}
            style={styles.avatar}
          />
        </View>
      )}

      {filteredPhrases.length === 0 ? (
        <View style={styles.emptyState}>
          <Library size={64} color="#9CA3AF" strokeWidth={1.5} />
          <Text style={styles.emptyStateTitle}>No phrases yet</Text>
          <Text style={styles.emptyStateText}>
            Add frequently used phrases for quick access during conversations
          </Text>
        </View>
      ) : (
        <FlatList
          data={filteredPhrases}
          renderItem={renderPhrase}
          keyExtractor={item => item.id}
          contentContainerStyle={styles.listContent}
        />
      )}

      <Modal
        visible={isAddModalVisible}
        animationType="slide"
        transparent
        onRequestClose={() => setIsAddModalVisible(false)}
      >
        <View style={styles.modalOverlay}>
          <View style={styles.modalContent}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Add New Phrase</Text>
              <TouchableOpacity onPress={() => setIsAddModalVisible(false)}>
                <X size={24} color="#6B7280" strokeWidth={2} />
              </TouchableOpacity>
            </View>

            <Text style={styles.label}>Phrase</Text>
            <TextInput
              style={styles.input}
              placeholder="Enter your phrase"
              value={newPhrase}
              onChangeText={setNewPhrase}
              multiline
              placeholderTextColor="#9CA3AF"
            />

            <Text style={styles.label}>Category</Text>
            <View style={styles.categoryGrid}>
              {Object.entries(categoryLabels).map(([key, label]) => (
                <TouchableOpacity
                  key={key}
                  style={[
                    styles.categoryOption,
                    newCategory === key && { borderColor: categoryColors[key], backgroundColor: categoryColors[key] + '10' }
                  ]}
                  onPress={() => setNewCategory(key as any)}
                >
                  <Text style={[
                    styles.categoryOptionText,
                    newCategory === key && { color: categoryColors[key], fontWeight: '600' }
                  ]}>
                    {label}
                  </Text>
                </TouchableOpacity>
              ))}
            </View>

            <TouchableOpacity
              style={[styles.submitButton, !newPhrase.trim() && styles.submitButtonDisabled]}
              onPress={addPhrase}
              disabled={!newPhrase.trim()}
            >
              <Text style={styles.submitButtonText}>Add Phrase</Text>
            </TouchableOpacity>
          </View>
        </View>
      </Modal>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F9FAFB',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingVertical: 16,
    backgroundColor: '#FFFFFF',
  },
  title: {
    fontSize: 28,
    fontWeight: '700',
    color: '#111827',
  },
  addButton: {
    width: 44,
    height: 44,
    borderRadius: 22,
    backgroundColor: '#EEF2FF',
    justifyContent: 'center',
    alignItems: 'center',
  },
  searchContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#FFFFFF',
    marginHorizontal: 20,
    marginVertical: 12,
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderRadius: 12,
    gap: 12,
  },
  searchInput: {
    flex: 1,
    fontSize: 16,
    color: '#111827',
  },
  categoryFilters: {
    flexDirection: 'row',
    paddingHorizontal: 20,
    paddingBottom: 12,
    gap: 8,
  },
  filterChip: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
    backgroundColor: '#FFFFFF',
    borderWidth: 1,
    borderColor: '#E5E7EB',
  },
  filterChipActive: {
    backgroundColor: '#4F46E5',
    borderColor: '#4F46E5',
  },
  filterText: {
    fontSize: 14,
    fontWeight: '500',
    color: '#6B7280',
  },
  filterTextActive: {
    color: '#FFFFFF',
  },
  listContent: {
    paddingHorizontal: 20,
    paddingBottom: 20,
  },
  phraseCard: {
    backgroundColor: '#FFFFFF',
    padding: 16,
    borderRadius: 16,
    marginBottom: 12,
  },
  phraseHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  phraseActions: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  playButton: {
    width: 28,
    height: 28,
    borderRadius: 14,
    backgroundColor: 'rgba(79, 70, 229, 0.1)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  categoryBadge: {
    paddingHorizontal: 12,
    paddingVertical: 4,
    borderRadius: 12,
  },
  categoryText: {
    fontSize: 12,
    fontWeight: '600',
  },
  usageCount: {
    fontSize: 12,
    color: '#9CA3AF',
    fontWeight: '500',
  },
  phraseText: {
    fontSize: 16,
    color: '#111827',
    lineHeight: 24,
  },
  emptyState: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingHorizontal: 40,
  },
  emptyStateTitle: {
    fontSize: 20,
    fontWeight: '600',
    color: '#111827',
    marginTop: 16,
    marginBottom: 8,
  },
  emptyStateText: {
    fontSize: 14,
    color: '#6B7280',
    textAlign: 'center',
    lineHeight: 21,
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'flex-end',
  },
  modalContent: {
    backgroundColor: '#FFFFFF',
    borderTopLeftRadius: 24,
    borderTopRightRadius: 24,
    padding: 24,
    paddingBottom: 40,
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 24,
  },
  modalTitle: {
    fontSize: 24,
    fontWeight: '700',
    color: '#111827',
  },
  label: {
    fontSize: 14,
    fontWeight: '600',
    color: '#374151',
    marginBottom: 8,
  },
  input: {
    backgroundColor: '#F9FAFB',
    borderWidth: 1,
    borderColor: '#E5E7EB',
    borderRadius: 12,
    padding: 16,
    fontSize: 16,
    marginBottom: 20,
    color: '#111827',
    minHeight: 80,
    textAlignVertical: 'top',
  },
  categoryGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
    marginBottom: 24,
  },
  categoryOption: {
    flex: 1,
    minWidth: '45%',
    padding: 14,
    borderRadius: 12,
    borderWidth: 2,
    borderColor: '#E5E7EB',
    alignItems: 'center',
  },
  categoryOptionText: {
    fontSize: 14,
    fontWeight: '500',
    color: '#6B7280',
  },
  submitButton: {
    backgroundColor: '#4F46E5',
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
  },
  submitButtonDisabled: {
    opacity: 0.5,
  },
  submitButtonText: {
    color: '#FFFFFF',
    fontSize: 16,
    fontWeight: '600',
  },
  // AI Suggestions Styles
  aiSection: {
    backgroundColor: '#FFFFFF',
    marginHorizontal: 20,
    marginBottom: 16,
    borderRadius: 12,
    padding: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.05,
    shadowRadius: 2,
    elevation: 1,
  },
  aiHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  aiTitleContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  aiTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1F2937',
  },
  generateButton: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    backgroundColor: '#8B5CF6',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 8,
  },
  generateButtonText: {
    color: '#FFFFFF',
    fontSize: 12,
    fontWeight: '500',
  },
  suggestionsScroll: {
    marginTop: 8,
  },
  suggestionCard: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    backgroundColor: '#F3F4F6',
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 8,
    marginRight: 8,
    borderWidth: 1,
    borderColor: '#E5E7EB',
  },
  suggestionText: {
    fontSize: 12,
    color: '#374151',
    fontWeight: '500',
  },
  // Avatar Section Styles
  avatarSection: {
    marginHorizontal: 20,
    marginBottom: 16,
  },
  avatar: {
    marginBottom: 0,
  },
});
