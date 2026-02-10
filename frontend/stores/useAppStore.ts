import { create } from 'zustand';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { Narrative, Service, Product, Client, EventMessage, ContentType } from '../types';

interface AppState {
  favorites: Set<string>;
  cachedNarratives: Narrative[];
  cachedServices: Service[];
  cachedProducts: Product[];
  cachedClients: Client[];
  cachedEventMessages: EventMessage[];
  addFavorite: (itemId: string, itemType: ContentType) => Promise<void>;
  removeFavorite: (itemId: string) => Promise<void>;
  isFavorite: (itemId: string) => boolean;
  loadFavorites: () => Promise<void>;
  cacheContent: (type: string, data: any[]) => Promise<void>;
  getCachedContent: (type: string) => any[];
}

export const useAppStore = create<AppState>((set, get) => ({
  favorites: new Set<string>(),
  cachedNarratives: [],
  cachedServices: [],
  cachedProducts: [],
  cachedClients: [],
  cachedEventMessages: [],

  addFavorite: async (itemId: string, itemType: ContentType) => {
    const favorites = new Set(get().favorites);
    favorites.add(itemId);
    set({ favorites });
    await AsyncStorage.setItem('favorites', JSON.stringify(Array.from(favorites)));
    
    // Sync with backend
    try {
      const BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;
      await fetch(`${BACKEND_URL}/api/favorites`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ item_id: itemId, item_type: itemType }),
      });
    } catch (error) {
      console.error('Failed to sync favorite:', error);
    }
  },

  removeFavorite: async (itemId: string) => {
    const favorites = new Set(get().favorites);
    favorites.delete(itemId);
    set({ favorites });
    await AsyncStorage.setItem('favorites', JSON.stringify(Array.from(favorites)));
    
    // Sync with backend
    try {
      const BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;
      await fetch(`${BACKEND_URL}/api/favorites/${itemId}`, {
        method: 'DELETE',
      });
    } catch (error) {
      console.error('Failed to remove favorite:', error);
    }
  },

  isFavorite: (itemId: string) => {
    return get().favorites.has(itemId);
  },

  loadFavorites: async () => {
    try {
      // Load from local storage first
      const stored = await AsyncStorage.getItem('favorites');
      if (stored) {
        set({ favorites: new Set(JSON.parse(stored)) });
      }
      
      // Sync with backend
      const BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;
      const response = await fetch(`${BACKEND_URL}/api/favorites`);
      const data = await response.json();
      const favoriteIds = new Set(data.map((f: any) => f.item_id));
      set({ favorites: favoriteIds });
      await AsyncStorage.setItem('favorites', JSON.stringify(Array.from(favoriteIds)));
    } catch (error) {
      console.error('Failed to load favorites:', error);
    }
  },

  cacheContent: async (type: string, data: any[]) => {
    const key = `cached${type.charAt(0).toUpperCase() + type.slice(1)}`;
    set({ [key]: data } as any);
    await AsyncStorage.setItem(`cache_${type}`, JSON.stringify(data));
  },

  getCachedContent: (type: string) => {
    const key = `cached${type.charAt(0).toUpperCase() + type.slice(1)}`;
    return (get() as any)[key] || [];
  },
}));