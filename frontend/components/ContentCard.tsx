import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useAppStore } from '../stores/useAppStore';

interface ContentCardProps {
  id: string;
  title: string;
  subtitle: string;
  tags?: string[];
  priority?: string;
  onPress: () => void;
  type: 'narrative' | 'service' | 'product' | 'client' | 'event_message';
}

export const ContentCard: React.FC<ContentCardProps> = ({
  id,
  title,
  subtitle,
  tags,
  priority,
  onPress,
  type,
}) => {
  const { isFavorite, addFavorite, removeFavorite } = useAppStore();
  const favorited = isFavorite(id);

  const handleFavoritePress = (e: any) => {
    e.stopPropagation();
    if (favorited) {
      removeFavorite(id);
    } else {
      addFavorite(id, type);
    }
  };

  const getPriorityColor = () => {
    if (!priority) return null;
    switch (priority) {
      case 'high': return '#ef4444';
      case 'medium': return '#f59e0b';
      case 'low': return '#10b981';
      default: return null;
    }
  };

  const priorityColor = getPriorityColor();

  return (
    <TouchableOpacity
      style={[
        styles.card,
        priorityColor && { borderLeftWidth: 4, borderLeftColor: priorityColor }
      ]}
      onPress={onPress}
      activeOpacity={0.7}
    >
      <View style={styles.cardHeader}>
        <View style={styles.cardTitleContainer}>
          <Text style={styles.cardTitle} numberOfLines={2}>{title}</Text>
          {priority && (
            <View style={[styles.priorityBadge, { backgroundColor: priorityColor }]}>
              <Text style={styles.priorityText}>{priority.toUpperCase()}</Text>
            </View>
          )}
        </View>
        <TouchableOpacity onPress={handleFavoritePress} hitSlop={{ top: 10, bottom: 10, left: 10, right: 10 }}>
          <Ionicons
            name={favorited ? 'star' : 'star-outline'}
            size={24}
            color={favorited ? '#fbbf24' : '#6b7280'}
          />
        </TouchableOpacity>
      </View>
      <Text style={styles.cardSubtitle} numberOfLines={3}>{subtitle}</Text>
      {tags && tags.length > 0 && (
        <View style={styles.tagsContainer}>
          {tags.slice(0, 3).map((tag, index) => (
            <View key={index} style={styles.tag}>
              <Text style={styles.tagText}>{tag}</Text>
            </View>
          ))}
          {tags.length > 3 && (
            <Text style={styles.moreTagsText}>+{tags.length - 3}</Text>
          )}
        </View>
      )}
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#ffffff',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 8,
  },
  cardTitleContainer: {
    flex: 1,
    marginRight: 8,
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#111827',
    marginBottom: 4,
  },
  priorityBadge: {
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 4,
    alignSelf: 'flex-start',
    marginTop: 4,
  },
  priorityText: {
    fontSize: 10,
    fontWeight: '700',
    color: '#ffffff',
  },
  cardSubtitle: {
    fontSize: 14,
    color: '#6b7280',
    lineHeight: 20,
    marginBottom: 12,
  },
  tagsContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  tag: {
    backgroundColor: '#e0f2fe',
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 12,
  },
  tagText: {
    fontSize: 12,
    color: '#0369a1',
    fontWeight: '500',
  },
  moreTagsText: {
    fontSize: 12,
    color: '#9ca3af',
    alignSelf: 'center',
  },
});