import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Modal,
  SafeAreaView,
  RefreshControl,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { ContentCard } from '../../components/ContentCard';
import { LoadingSpinner, EmptyState } from '../../components/LoadingState';
import { api } from '../../utils/api';
import { Narrative, EventMessage } from '../../types';
import { useAppStore } from '../../stores/useAppStore';

export default function HomeScreen() {
  const [narratives, setNarratives] = useState<Narrative[]>([]);
  const [eventMessages, setEventMessages] = useState<EventMessage[]>([]);
  const [settings, setSettings] = useState({ welcome_title: '', welcome_subtitle: '' });
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [selectedItem, setSelectedItem] = useState<any>(null);
  const [modalVisible, setModalVisible] = useState(false);
  const { cacheContent, favorites } = useAppStore();

  const loadData = async () => {
    try {
      const [narrativesData, messagesData, settingsData] = await Promise.all([
        api.getNarratives(),
        api.getEventMessages(),
        fetch(`${process.env.EXPO_PUBLIC_BACKEND_URL}/api/settings`).then(r => r.json()),
      ]);
      setNarratives(narrativesData);
      setEventMessages(messagesData);
      setSettings(settingsData);
      cacheContent('narratives', narrativesData);
      cacheContent('eventMessages', messagesData);
    } catch (error) {
      console.error('Failed to load data:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    loadData();
  };

  const openDetail = (item: any, type: string) => {
    setSelectedItem({ ...item, type });
    setModalVisible(true);
  };

  const favoriteItems = [...narratives, ...eventMessages].filter((item) =>
    favorites.has(item._id)
  );

  if (loading) {
    return <LoadingSpinner message="Loading content..." />;
  }

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView
        style={styles.scrollView}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
      >
        {/* Welcome Section */}
        <View style={styles.welcomeSection}>
          <Text style={styles.welcomeTitle}>{settings.welcome_title || 'Welcome to Sapphire 2025'}</Text>
          <Text style={styles.welcomeSubtitle}>
            {settings.welcome_subtitle || 'Quick access to key narratives, services, and client stories for effective customer conversations.'}
          </Text>
        </View>

        {/* Favorites Section */}
        {favoriteItems.length > 0 && (
          <View style={styles.section}>
            <View style={styles.sectionHeader}>
              <Ionicons name="star" size={24} color="#fbbf24" />
              <Text style={styles.sectionTitle}>Quick Access</Text>
            </View>
            {favoriteItems.slice(0, 3).map((item) => (
              <ContentCard
                key={item._id}
                id={item._id}
                title={item.title}
                subtitle={'content' in item ? item.content.substring(0, 100) + '...' : ''}
                tags={item.tags}
                onPress={() => openDetail(item, 'narrative')}
                type="narrative"
              />
            ))}
          </View>
        )}

        {/* High Priority Messages */}
        <View style={styles.section}>
          <View style={styles.sectionHeader}>
            <Ionicons name="megaphone" size={24} color="#ef4444" />
            <Text style={styles.sectionTitle}>Sapphire Priorities</Text>
          </View>
          {eventMessages
            .filter((msg) => msg.priority === 'high')
            .map((message) => (
              <ContentCard
                key={message._id}
                id={message._id}
                title={message.title}
                subtitle={message.content}
                tags={message.tags}
                priority={message.priority}
                onPress={() => openDetail(message, 'event_message')}
                type="event_message"
              />
            ))}
        </View>

        {/* Company Narratives */}
        <View style={styles.section}>
          <View style={styles.sectionHeader}>
            <Ionicons name="document-text" size={24} color="#2563eb" />
            <Text style={styles.sectionTitle}>Company Narratives</Text>
          </View>
          {narratives.map((narrative) => (
            <ContentCard
              key={narrative._id}
              id={narrative._id}
              title={narrative.title}
              subtitle={narrative.content.substring(0, 120) + '...'}
              tags={narrative.tags}
              onPress={() => openDetail(narrative, 'narrative')}
              type="narrative"
            />
          ))}
        </View>

        {/* All Event Messages */}
        <View style={styles.section}>
          <View style={styles.sectionHeader}>
            <Ionicons name="calendar" size={24} color="#8b5cf6" />
            <Text style={styles.sectionTitle}>Event Messages</Text>
          </View>
          {eventMessages.map((message) => (
            <ContentCard
              key={message._id}
              id={message._id}
              title={message.title}
              subtitle={message.content}
              tags={message.tags}
              priority={message.priority}
              onPress={() => openDetail(message, 'event_message')}
              type="event_message"
            />
          ))}
        </View>
      </ScrollView>

      {/* Detail Modal */}
      <Modal
        visible={modalVisible}
        animationType="slide"
        onRequestClose={() => setModalVisible(false)}
      >
        <SafeAreaView style={styles.modalContainer}>
          <View style={styles.modalHeader}>
            <Text style={styles.modalTitle}>{selectedItem?.title}</Text>
            <TouchableOpacity onPress={() => setModalVisible(false)}>
              <Ionicons name="close" size={28} color="#111827" />
            </TouchableOpacity>
          </View>
          <ScrollView style={styles.modalContent}>
            <Text style={styles.modalText}>{selectedItem?.content}</Text>
            {selectedItem?.tags && selectedItem.tags.length > 0 && (
              <View style={styles.modalTags}>
                {selectedItem.tags.map((tag: string, index: number) => (
                  <View key={index} style={styles.modalTag}>
                    <Text style={styles.modalTagText}>{tag}</Text>
                  </View>
                ))}
              </View>
            )}
          </ScrollView>
        </SafeAreaView>
      </Modal>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f9fafb',
  },
  scrollView: {
    flex: 1,
  },
  welcomeSection: {
    backgroundColor: '#2563eb',
    padding: 24,
    marginBottom: 16,
  },
  welcomeTitle: {
    fontSize: 24,
    fontWeight: '700',
    color: '#ffffff',
    marginBottom: 8,
  },
  welcomeSubtitle: {
    fontSize: 16,
    color: '#dbeafe',
    lineHeight: 22,
  },
  section: {
    paddingHorizontal: 16,
    marginBottom: 24,
  },
  sectionHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 16,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: '#111827',
    marginLeft: 8,
  },
  modalContainer: {
    flex: 1,
    backgroundColor: '#ffffff',
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#e5e7eb',
  },
  modalTitle: {
    flex: 1,
    fontSize: 20,
    fontWeight: '700',
    color: '#111827',
    marginRight: 16,
  },
  modalContent: {
    flex: 1,
    padding: 16,
  },
  modalText: {
    fontSize: 16,
    color: '#374151',
    lineHeight: 24,
    marginBottom: 16,
  },
  modalTags: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    marginTop: 16,
  },
  modalTag: {
    backgroundColor: '#e0f2fe',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 12,
  },
  modalTagText: {
    fontSize: 14,
    color: '#0369a1',
    fontWeight: '500',
  },
});