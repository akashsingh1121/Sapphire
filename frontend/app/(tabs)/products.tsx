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
import { Product } from '../../types';
import { useAppStore } from '../../stores/useAppStore';

export default function ProductsScreen() {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [selectedProduct, setSelectedProduct] = useState<Product | null>(null);
  const [modalVisible, setModalVisible] = useState(false);
  const { cacheContent } = useAppStore();

  const loadData = async () => {
    try {
      const data = await api.getProducts();
      setProducts(data);
      cacheContent('products', data);
    } catch (error) {
      console.error('Failed to load products:', error);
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

  const openDetail = (product: Product) => {
    setSelectedProduct(product);
    setModalVisible(true);
  };

  if (loading) {
    return <LoadingSpinner message="Loading products..." />;
  }

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView
        style={styles.scrollView}
        contentContainerStyle={styles.contentContainer}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
      >
        {products.map((product) => (
          <ContentCard
            key={product._id}
            id={product._id}
            title={product.name}
            subtitle={product.description}
            tags={product.tags}
            onPress={() => openDetail(product)}
            type="product"
          />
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
            <Text style={styles.modalTitle}>{selectedProduct?.name}</Text>
            <TouchableOpacity onPress={() => setModalVisible(false)}>
              <Ionicons name="close" size={28} color="#111827" />
            </TouchableOpacity>
          </View>
          <ScrollView style={styles.modalContent}>
            <Text style={styles.modalText}>{selectedProduct?.description}</Text>
            
            {selectedProduct?.differentiators && selectedProduct.differentiators.length > 0 && (
              <>
                <Text style={styles.sectionTitle}>Key Differentiators</Text>
                {selectedProduct.differentiators.map((diff, index) => (
                  <View key={index} style={styles.listItem}>
                    <Ionicons name="star" size={20} color="#fbbf24" />
                    <Text style={styles.listText}>{diff}</Text>
                  </View>
                ))}
              </>
            )}
            
            {selectedProduct?.use_cases && selectedProduct.use_cases.length > 0 && (
              <>
                <Text style={styles.sectionTitle}>Use Cases</Text>
                {selectedProduct.use_cases.map((useCase, index) => (
                  <View key={index} style={styles.listItem}>
                    <Ionicons name="bulb" size={20} color="#8b5cf6" />
                    <Text style={styles.listText}>{useCase}</Text>
                  </View>
                ))}
              </>
            )}
            
            {selectedProduct?.tags && selectedProduct.tags.length > 0 && (
              <View style={styles.modalTags}>
                {selectedProduct.tags.map((tag, index) => (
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
  contentContainer: {
    padding: 16,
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
    marginBottom: 24,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '700',
    color: '#111827',
    marginBottom: 12,
    marginTop: 8,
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