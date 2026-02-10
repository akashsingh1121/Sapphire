export interface Narrative {
  _id: string;
  title: string;
  content: string;
  category: string;
  tags: string[];
  created_at: string;
}

export interface Service {
  _id: string;
  name: string;
  short_description: string;
  full_description: string;
  key_features: string[];
  tags: string[];
  created_at: string;
}

export interface Product {
  _id: string;
  name: string;
  description: string;
  differentiators: string[];
  use_cases: string[];
  tags: string[];
  created_at: string;
}

export interface Client {
  _id: string;
  name: string;
  industry: string;
  logo_url?: string;
  use_case_summary: string;
  services_provided: string[];
  tags: string[];
  created_at: string;
}

export interface EventMessage {
  _id: string;
  title: string;
  content: string;
  priority: string;
  tags: string[];
  created_at: string;
}

export interface SearchResults {
  narratives: Narrative[];
  services: Service[];
  products: Product[];
  clients: Client[];
  event_messages: EventMessage[];
}

export type ContentType = 'narrative' | 'service' | 'product' | 'client' | 'event_message';

export interface Favorite {
  _id: string;
  item_id: string;
  item_type: ContentType;
  created_at: string;
}