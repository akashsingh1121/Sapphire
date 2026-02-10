import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  Modal,
  SafeAreaView,
  RefreshControl,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { TouchableOpacity } from 'react-native';
import { ContentCard } from '../../components/ContentCard';
import { LoadingSpinner } from '../../components/LoadingState';
import { api } from '../../utils/api';
import { Client } from '../../types';
import { useAppStore } from '../../stores/useAppStore';

export default function ClientsScreen() {
  const [clients, setClients] = useState<Client[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [selectedClient, setSelectedClient] = useState<Client | null>(null);
  const [modalVisible, setModalVisible] = useState(false);
  const { cacheContent } = useAppStore();

  const loadData = async () => {
    try {
      const data = await api.getClients();
      setClients(data);
      cacheContent('clients', data);
    } catch (error) {
      console.error('Failed to load clients:', error);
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

  const openDetail = (client: Client) => {
    setSelectedClient(client);
    setModalVisible(true);
  };

  // Group clients by industry
  const clientsByIndustry = clients.reduce((acc, client) => {
    if (!acc[client.industry]) {
      acc[client.industry] = [];
    }
    acc[client.industry].push(client);
    return acc;
  }, {} as Record<string, Client[]>);

  const industries = Object.keys(clientsByIndustry);

  if (loading) {
    return <LoadingSpinner message="Loading clients..." />;
  }

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView
        style={styles.scrollView}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
      >
        {industries.map((industry) => (
          <View key={industry} style={styles.industrySection}>
            <View style={styles.industryHeader}>
              <Ionicons name="briefcase" size={20} color="#2563eb" />
              <Text style={styles.industryTitle}>{industry}</Text>
            </View>
            {clientsByIndustry[industry].map((client) => (
              <ContentCard
                key={client._id}
                id={client._id}
                title={client.name}
                subtitle={client.use_case_summary}
                tags={client.tags}
                onPress={() => openDetail(client)}
                type="client"
              />
            ))}
          </View>
        ))}
      </ScrollView>

      {/* Detail Modal */}
      <Modal
        visible={modalVisible}
        animationType="slide"
        onRequestClose={() => setModalVisible(false)}
      >
        <SafeAreaView style={styles.modalContainer}>
          <View style={styles.modalHeader}>
            <Text style={styles.modalTitle}>{selectedClient?.name}</Text>
            <TouchableOpacity onPress={() => setModalVisible(false)}>
              <Ionicons name="close" size={28} color="#111827" />
            </TouchableOpacity>
          </View>
          <ScrollView style={styles.modalContent}>
            <View style={styles.industryBadge}>
              <Ionicons name="briefcase" size={16} color="#2563eb" />
              <Text style={styles.industryBadgeText}>{selectedClient?.industry}</Text>
            </View>
            
            <Text style={styles.sectionTitle}>Use Case Summary</Text>
            <Text style={styles.modalText}>{selectedClient?.use_case_summary}</Text>
            
            {selectedClient?.services_provided && selectedClient.services_provided.length > 0 && (
              <>
                <Text style={styles.sectionTitle}>Services Provided</Text>
                {selectedClient.services_provided.map((service, index) => (
                  <View key={index} style={styles.serviceItem}>
                    <Ionicons name="checkmark-circle" size={20} color="#10b981" />
                    <Text style={styles.serviceText}>{service}</Text>
                  </View>
                ))}
              </>
            )}
            
            {selectedClient?.tags && selectedClient.tags.length > 0 && (
              <View style={styles.modalTags}>
                {selectedClient.tags.map((tag, index) => (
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
  industrySection: {
    paddingHorizontal: 16,
    marginBottom: 24,
  },
  industryHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
    marginTop: 8,
  },
  industryTitle: {
    fontSize: 18,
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
  industryBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#dbeafe',
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 8,
    alignSelf: 'flex-start',
    marginBottom: 20,
  },
  industryBadgeText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#2563eb',
    marginLeft: 6,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '700',
    color: '#111827',
    marginBottom: 12,
  },
  modalText: {
    fontSize: 16,
    color: '#374151',
    lineHeight: 24,
    marginBottom: 24,
  },
  serviceItem: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    marginBottom: 12,
  },
  serviceText: {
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