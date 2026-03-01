import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import * as api from '../api/client';
import './Dashboard.css';

export default function Dashboard() {
  const { user, logout } = useAuth();
  const [connections, setConnections] = useState<api.BrokerConnection[]>([]);
  const [brokers, setBrokers] = useState<api.BrokerInfo[]>([]);
  const [orders, setOrders] = useState<api.Order[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const [connRes, brokRes, ordRes] = await Promise.all([
          api.listConnections(),
          api.listBrokers(),
          api.listOrders(),
        ]);
        if (!cancelled) {
          setConnections(connRes);
          setBrokers(brokRes);
          setOrders(ordRes);
        }
      } catch (e) {
        if (!cancelled) setError(e instanceof Error ? e.message : 'Erro ao carregar');
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    load();
    return () => { cancelled = true; };
  }, []);

  if (loading) {
    return (
      <div className="dashboard">
        <header className="dashboard-header">
          <h1>iATrader</h1>
          <div className="user">Carregando…</div>
        </header>
        <div className="dashboard-loading">Carregando…</div>
      </div>
    );
  }

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>iATrader</h1>
        <div className="user">
          <span>{user?.email}</span>
          <Link to="/brokers">Corretoras</Link>
          <Link to="/orders">Ordens</Link>
          <button type="button" onClick={logout} className="btn-logout">Sair</button>
        </div>
      </header>

      {error && <div className="dashboard-error">{error}</div>}

      <main className="dashboard-main">
        <section className="card">
          <h2>Resumo</h2>
          <p>O sistema opera 24h no servidor, mesmo com você offline. Conecte uma corretora e ative estratégias.</p>
          <div className="stats">
            <div className="stat">
              <span className="stat-value">{connections.length}</span>
              <span className="stat-label">Conexões ativas</span>
            </div>
            <div className="stat">
              <span className="stat-value">{orders.length}</span>
              <span className="stat-label">Ordens (total)</span>
            </div>
          </div>
        </section>

        <section className="card">
          <h2>Suas conexões</h2>
          {connections.length === 0 ? (
            <p className="empty">Nenhuma corretora conectada. <Link to="/brokers">Conectar corretora</Link></p>
          ) : (
            <ul className="connection-list">
              {connections.map((c) => (
                <li key={c.id} className={c.status === 'connected' ? 'connected' : ''}>
                  <span className="broker-name">{c.broker_slug}</span>
                  <span className="broker-user">{c.username}</span>
                  <span className="broker-status">{c.status}</span>
                  {c.balance != null && <span className="broker-balance">R$ {c.balance.toFixed(2)}</span>}
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="card">
          <h2>Corretoras disponíveis</h2>
          <ul className="broker-list">
            {brokers.slice(0, 6).map((b) => (
              <li key={b.slug}>
                <Link to={`/brokers?connect=${b.slug}`}>{b.name}</Link>
              </li>
            ))}
          </ul>
        </section>
      </main>
    </div>
  );
}
