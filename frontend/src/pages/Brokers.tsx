import { useState, useEffect } from 'react';
import { useSearchParams, Link } from 'react-router-dom';
import * as api from '../api/client';
import './Brokers.css';

export default function Brokers() {
  const [searchParams] = useSearchParams();
  const connectSlug = searchParams.get('connect');

  const [brokers, setBrokers] = useState<api.BrokerInfo[]>([]);
  const [connections, setConnections] = useState<api.BrokerConnection[]>([]);
  const [loading, setLoading] = useState(true);
  const [connecting, setConnecting] = useState<string | null>(null);
  const [error, setError] = useState('');
  const [form, setForm] = useState({ broker_slug: connectSlug || '', username: '', password: '' });

  useEffect(() => {
    if (connectSlug) setForm((f) => ({ ...f, broker_slug: connectSlug }));
  }, [connectSlug]);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const [b, c] = await Promise.all([api.listBrokers(), api.listConnections()]);
        if (!cancelled) {
          setBrokers(b);
          setConnections(c);
        }
      } catch (e) {
        if (!cancelled) setError(e instanceof Error ? e.message : 'Erro');
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    load();
    return () => { cancelled = true; };
  }, []);

  async function handleConnect(e: React.FormEvent) {
    e.preventDefault();
    setError('');
    setConnecting(form.broker_slug);
    try {
      await api.connectBroker(form.broker_slug, form.username, form.password);
      const conn = await api.listConnections();
      setConnections(conn);
      setForm((f) => ({ ...f, username: '', password: '' }));
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Falha ao conectar');
    } finally {
      setConnecting(null);
    }
  }

  async function handleDisconnect(id: number) {
    setError('');
    try {
      await api.disconnectBroker(id);
      setConnections((prev) => prev.filter((c) => c.id !== id));
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Falha ao desconectar');
    }
  }

  if (loading) return <div className="brokers-page"><p>Carregando…</p></div>;

  return (
    <div className="brokers-page">
      <div className="brokers-header">
        <p><Link to="/dashboard">← Dashboard</Link></p>
        <h1>Corretoras</h1>
        <p>Conecte sua conta. O backend autentica na corretora e opera 24h no servidor.</p>
      </div>

      {error && <div className="brokers-error">{error}</div>}

      <section className="brokers-card">
        <h2>Conectar corretora</h2>
        <form onSubmit={handleConnect} className="brokers-form">
          <label>
            Corretora
            <select
              value={form.broker_slug}
              onChange={(e) => setForm((f) => ({ ...f, broker_slug: e.target.value }))}
              required
            >
              <option value="">Selecione</option>
              {brokers.map((b) => (
                <option key={b.slug} value={b.slug}>{b.name}</option>
              ))}
            </select>
          </label>
          <label>
            Email / Usuário (corretora)
            <input
              type="text"
              placeholder="email@corretora.com"
              value={form.username}
              onChange={(e) => setForm((f) => ({ ...f, username: e.target.value }))}
              required
            />
          </label>
          <label>
            Senha (corretora)
            <input
              type="password"
              placeholder="••••••••"
              value={form.password}
              onChange={(e) => setForm((f) => ({ ...f, password: e.target.value }))}
              required
            />
          </label>
          <button type="submit" disabled={!!connecting}>
            {connecting ? 'Conectando…' : 'Conectar'}
          </button>
        </form>
      </section>

      <section className="brokers-card">
        <h2>Suas conexões</h2>
        {connections.length === 0 ? (
          <p className="empty">Nenhuma conexão. Use o formulário acima.</p>
        ) : (
          <ul className="connections-list">
            {connections.map((c) => (
              <li key={c.id}>
                <div className="conn-info">
                  <span className="conn-broker">{c.broker_slug}</span>
                  <span className="conn-user">{c.username}</span>
                  <span className={`conn-status ${c.status}`}>{c.status}</span>
                  {c.balance != null && <span className="conn-balance">R$ {c.balance.toFixed(2)}</span>}
                </div>
                <button type="button" onClick={() => handleDisconnect(c.id)} className="btn-disconnect">
                  Desconectar
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
