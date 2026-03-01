const API_BASE = '/api';

export type User = {
  id: number;
  email: string;
  full_name: string | null;
  is_active: boolean;
  created_at: string;
};

export type TokenResponse = {
  access_token: string;
  token_type: string;
  user: User;
  expires_in?: number;
};

export type BrokerInfo = {
  slug: string;
  name: string;
  logo_url?: string;
  is_available: boolean;
};

export type BrokerConnection = {
  id: number;
  broker_slug: string;
  username: string;
  status: string;
  balance: number | null;
  last_sync_at: string | null;
  is_active: boolean;
  created_at: string;
};

export type Order = {
  id: number;
  broker_order_id: string | null;
  action: string;
  amount: number;
  asset: string | null;
  status: string;
  result: string | null;
  profit: number | null;
  strategy_source: string | null;
  created_at: string;
};

function getToken(): string | null {
  return localStorage.getItem('token');
}

function getHeaders(includeAuth = true): HeadersInit {
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
  };
  const token = getToken();
  if (includeAuth && token) {
    (headers as Record<string, string>)['Authorization'] = `Bearer ${token}`;
  }
  return headers;
}

export async function login(email: string, password: string): Promise<TokenResponse> {
  const res = await fetch(`${API_BASE}/auth/login`, {
    method: 'POST',
    headers: getHeaders(false),
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || 'Login falhou');
  }
  return res.json();
}

export async function register(email: string, password: string, full_name?: string): Promise<TokenResponse> {
  const res = await fetch(`${API_BASE}/auth/register`, {
    method: 'POST',
    headers: getHeaders(false),
    body: JSON.stringify({ email, password, full_name }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || 'Registro falhou');
  }
  return res.json();
}

export async function me(): Promise<User> {
  const res = await fetch(`${API_BASE}/auth/me`, {
    headers: getHeaders(),
  });
  if (!res.ok) throw new Error('Não autenticado');
  return res.json();
}

export async function listBrokers(): Promise<BrokerInfo[]> {
  const res = await fetch(`${API_BASE}/brokers/`, { headers: getHeaders() });
  if (!res.ok) throw new Error('Falha ao listar corretoras');
  return res.json();
}

export async function connectBroker(broker_slug: string, username: string, password: string): Promise<BrokerConnection> {
  const res = await fetch(`${API_BASE}/brokers/connect`, {
    method: 'POST',
    headers: getHeaders(),
    body: JSON.stringify({ broker_slug, username, password }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || 'Falha ao conectar');
  }
  return res.json();
}

export async function listConnections(): Promise<BrokerConnection[]> {
  const res = await fetch(`${API_BASE}/brokers/connections`, { headers: getHeaders() });
  if (!res.ok) throw new Error('Falha ao listar conexões');
  return res.json();
}

export async function disconnectBroker(connectionId: number): Promise<void> {
  const res = await fetch(`${API_BASE}/brokers/connections/${connectionId}`, { method: 'DELETE', headers: getHeaders() });
  if (!res.ok) throw new Error('Falha ao desconectar');
}

export async function listOrders(): Promise<Order[]> {
  const res = await fetch(`${API_BASE}/orders/`, { headers: getHeaders() });
  if (!res.ok) throw new Error('Falha ao listar ordens');
  return res.json();
}

export async function createOrder(payload: {
  broker_connection_id: number;
  action: string;
  amount: number;
  asset?: string;
  strategy_source?: string;
}): Promise<Order> {
  const res = await fetch(`${API_BASE}/orders/`, {
    method: 'POST',
    headers: getHeaders(),
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || 'Falha ao criar ordem');
  }
  return res.json();
}

export async function getCandles(broker_slug: string, asset = 'default'): Promise<{ candles: Array<{ time: number; open: number; high: number; low: number; close: number }> }> {
  const res = await fetch(`${API_BASE}/candles/?broker_slug=${encodeURIComponent(broker_slug)}&asset=${encodeURIComponent(asset)}`, {
    headers: getHeaders(),
  });
  if (!res.ok) throw new Error('Falha ao carregar velas');
  return res.json();
}

export function getWebSocketUrl(): string {
  const token = getToken();
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  const host = window.location.host;
  return `${protocol}//${host}/api/ws?token=${token || ''}`;
}
