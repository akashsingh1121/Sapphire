import React, { useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  Modal,
  SafeAreaView,
  TouchableOpacity,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { SearchBar } from '../../components/SearchBar';
import { ContentCard } from '../../components/ContentCard';
import { EmptyState, LoadingSpinner } from '../../components/LoadingState';
import { api } from '../../utils/api';
import { SearchResults } from '../../types';

export default function SearchScreen() {
  const [searchQuery, setSearchQuery] = useState('');
  const [results, setResults] = useState<SearchResults | null>(null);
  const [loading, setLoading] = useState(false);
  const [selectedItem, setSelectedItem] = useState<any>(null);
  const [modalVisible, setModalVisible] = useState(false);

  const handleSearch = async (query: string) => {
    setSearchQuery(query);
    if (!query.trim()) {
      setResults(null);
      return;
    }

    setLoading(true);
    try {
      const data = await api.search(query);
      setResults(data);
    } catch (error) {
      console.error('Search failed:', error);
    } finally {
      setLoading(false);
    }
  };

  const openDetail = (item: any, type: string) => {
    setSelectedItem({ ...item, type });
    setModalVisible(true);
  };

  const getTotalResults = () => {
    if (!results) return 0;
    return (
      results.narratives.length +
      results.services.length +
      results.products.length +
      results.clients.length +
      results.event_messages.length
    );
  };

  const renderSection = (title: string, items: any[], type: string, icon: string, color: string) => {
    if (items.length === 0) return null;

    return (
      <View style={styles.section}>
        <View style={styles.sectionHeader}>
          <Ionicons name={icon as any} size={20} color={color} />
          <Text style={styles.sectionTitle}>
            {title} ({items.length})
          </Text>
        </View>
        {items.map((item) => (
          <ContentCard
            key={item._id}
            id={item._id}
            title={item.title || item.name}
            subtitle={
              item.content?.substring(0, 100) ||
              item.short_description ||
              item.description?.substring(0, 100) ||
              item.use_case_summary?.substring(0, 100) ||
              ''
            }
            tags={item.tags}
            priority={item.priority}
            onPress={() => openDetail(item, type)}
            type={type as any}
          />
        ))}
      </View>
    );
  };

  return (
    <SafeAreaView style={styles.container}>
      <SearchBar onSearch={handleSearch} placeholder="Search narratives, services, products..." />

      {loading ? (
        <LoadingSpinner message="Searching..." />
      ) : results ? (
        getTotalResults() === 0 ? (
          <EmptyState message={`No results found for "${searchQuery}"`} />
        ) : (
          <ScrollView style={styles.scrollView}>
            <View style={styles.resultsHeader}>
              <Text style={styles.resultsText}>
                Found {getTotalResults()} result{getTotalResults() !== 1 ? 's' : ''} for "
                {searchQuery}"
              </Text>
            </View>

            {renderSection('Narratives', results.narratives, 'narrative', 'document-text', '#2563eb')}
            {renderSection('Services', results.services, 'service', 'briefcase', '#059669')}
            {renderSection('Products', results.products, 'product', 'cube', '#8b5cf6')}
            {renderSection('Clients', results.clients, 'client', 'people', '#f59e0b')}
            {renderSection('Event Messages', results.event_messages, 'event_message', 'megaphone', '#ef4444')}
          </ScrollView>
        )
      ) : (
        <View style={styles.emptyContainer}>
          <Ionicons name="search" size={64} color="#d1d5db" />
          <Text style={styles.emptyTitle}>Search Acuiti Labs Content</Text>
          <Text style={styles.emptyText}>
            Find narratives, services, products, clients, and event messages quickly
          </Text>
        </View>
      )}

      {/* Detail Modal */}
      <Modal
        visible={modalVisible}
        animationType="slide"
        onRequestClose={() => setModalVisible(false)}
      >
        <SafeAreaView style={styles.modalContainer}>
          <View style={styles.modalHeader}>
            <Text style={styles.modalTitle}>
              {selectedItem?.title || selectedItem?.name}
            </Text>
            <TouchableOpacity onPress={() => setModalVisible(false)}>
              <Ionicons name="close" size={28} color="#111827" />
            </TouchableOpacity>
          </View>
          <ScrollView style={styles.modalContent}>
            <Text style={styles.modalText}>
              {selectedItem?.content ||
                selectedItem?.full_description ||
                selectedItem?.description ||
                selectedItem?.use_case_summary ||
                ''}
            </Text>

            {selectedItem?.key_features && selectedItem.key_features.length > 0 && (
              <>
                <Text style={styles.sectionTitleModal}>Key Features</Text>
                {selectedItem.key_features.map((feature: string, index: number) => (
                  <View key={index} style={styles.listItem}>
                    <Ionicons name="checkmark-circle" size={20} color="#10b981" />
                    <Text style={styles.listText}>{feature}</Text>
                  </View>
                ))}
              </>
            )}

            {selectedItem?.differentiators && selectedItem.differentiators.length > 0 && (
              <>
                <Text style={styles.sectionTitleModal}>Differentiators</Text>
                {selectedItem.differentiators.map((diff: string, index: number) => (
                  <View key={index} style={styles.listItem}>
                    <Ionicons name="star" size={20} color="#fbbf24" />
                    <Text style={styles.listText}>{diff}</Text>
                  </View>
                ))}
              </>
            )}

            {selectedItem?.services_provided && selectedItem.services_provided.length > 0 && (
              <>
                <Text style={styles.sectionTitleModal}>Services Provided</Text>
                {selectedItem.services_provided.map((service: string, index: number) => (
                  <View key={index} style={styles.listItem}>
                    <Ionicons name="checkmark-circle" size={20} color="#10b981" />
                    <Text style={styles.listText}>{service}</Text>
                  </View>
                ))}
              </>
            )}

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
  resultsHeader: {
    paddingHorizontal: 16,
    paddingVertical: 12,
    backgroundColor: '#ffffff',
    borderBottomWidth: 1,
    borderBottomColor: '#e5e7eb',
  },
  resultsText: {
    fontSize: 14,
    color: '#6b7280',
    fontWeight: '500',
  },
  section: {
    paddingHorizontal: 16,
    marginTop: 16,
    marginBottom: 8,
  },
  sectionHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: '700',
    color: '#111827',
    marginLeft: 8,
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 32,
  },
  emptyTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: '#111827',
    marginTop: 16,
    marginBottom: 8,
  },
  emptyText: {
    fontSize: 16,
    color: '#6b7280',
    textAlign: 'center',
    lineHeight: 22,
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
  sectionTitleModal: {
    fontSize: 18,
    fontWeight: '700',
    color: '#111827',
    marginTop: 16,
    marginBottom: 12,
  },
  listItem: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    marginBottom: 12,
  },
  listText: {
    flex: 1,
    fontSize: 15,
    color: '#4b5563',
    marginLeft: 12,
    lineHeight: 22,
  },
  modalTags: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    marginTop: 24,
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
