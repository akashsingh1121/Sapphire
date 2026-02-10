const BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

export const api = {
  // Narratives
  getNarratives: async (category?: string) => {
    const url = category 
      ? `${BACKEND_URL}/api/narratives?category=${category}`
      : `${BACKEND_URL}/api/narratives`;
    const response = await fetch(url);
    return response.json();
  },

  getNarrative: async (id: string) => {
    const response = await fetch(`${BACKEND_URL}/api/narratives/${id}`);
    return response.json();
  },

  // Services
  getServices: async () => {
    const response = await fetch(`${BACKEND_URL}/api/services`);
    return response.json();
  },

  getService: async (id: string) => {
    const response = await fetch(`${BACKEND_URL}/api/services/${id}`);
    return response.json();
  },

  // Products
  getProducts: async () => {
    const response = await fetch(`${BACKEND_URL}/api/products`);
    return response.json();
  },

  getProduct: async (id: string) => {
    const response = await fetch(`${BACKEND_URL}/api/products/${id}`);
    return response.json();
  },

  // Clients
  getClients: async (industry?: string) => {
    const url = industry 
      ? `${BACKEND_URL}/api/clients?industry=${industry}`
      : `${BACKEND_URL}/api/clients`;
    const response = await fetch(url);
    return response.json();
  },

  getClient: async (id: string) => {
    const response = await fetch(`${BACKEND_URL}/api/clients/${id}`);
    return response.json();
  },

  // Event Messages
  getEventMessages: async () => {
    const response = await fetch(`${BACKEND_URL}/api/event-messages`);
    return response.json();
  },

  getEventMessage: async (id: string) => {
    const response = await fetch(`${BACKEND_URL}/api/event-messages/${id}`);
    return response.json();
  },

  // Search
  search: async (query: string) => {
    const response = await fetch(`${BACKEND_URL}/api/search?q=${encodeURIComponent(query)}`);
    return response.json();
  },
};