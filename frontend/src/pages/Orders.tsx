import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import * as api from '../api/client';
import './Orders.css';

export default function Orders() {
  const [orders, setOrders] = useState<api.Order[]>([]);
  const [connections, setConnections] = useState<api.BrokerConnection[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [sending, setSending] = useState(false);
  const [manual, setManual] = useState({ broker_connection_id: 0, action: 'CALL', amount: 10 });

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const [o, c] = await Promise.all([api.listOrders(), api.listConnections()]);
        if (!cancelled) {
          setOrders(o);
          setConnections(c.filter((x) => x.status === 'connected'));
          if (c.filter((x) => x.status === 'connected').length > 0 && manual.broker_connection_id === 0) {
            setManual((m) => ({ ...m, broker_connection_id: c.filter((x) => x.status === 'connected')[0].id }));
          }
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

  async function handleSendOrder(e: React.FormEvent) {
    e.preventDefault();
    setError('');
    setSending(true);
    try {
      const order = await api.createOrder({
        broker_connection_id: manual.broker_connection_id,
        action: manual.action,
        amount: manual.amount,
        strategy_source: 'manual',
      });
      setOrders((prev) => [order, ...prev]);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Falha ao enviar ordem');
    } finally {
      setSending(false);
    }
  }

  if (loading) return <div className="orders-page"><p>Carregando…</p></div>;

  return (
    <div className="orders-page">
      <div className="orders-header">
        <p><Link to="/dashboard">← Dashboard</Link></p>
        <h1>Ordens</h1>
        <p>Ordens são executadas no backend, mesmo com você offline.</p>
      </div>

      {error && <div className="orders-error">{error}</div>}

      {connections.length > 0 && (
        <section className="orders-card">
          <h2>Enviar ordem manual</h2>
          <form onSubmit={handleSendOrder} className="orders-form">
            <label>
              Conexão
              <select
                value={manual.broker_connection_id}
                onChange={(e) => setManual((m) => ({ ...m, broker_connection_id: Number(e.target.value) }))}
              >
                {connections.map((c) => (
                  <option key={c.id} value={c.id}>{c.broker_slug} – {c.username}</option>
                ))}
              </select>
            </label>
            <label>
              Direção
              <select
                value={manual.action}
                onChange={(e) => setManual((m) => ({ ...m, action: e.target.value }))}
              >
                <option value="CALL">CALL</option>
                <option value="PUT">PUT</option>
              </select>
            </label>
            <label>
              Valor
              <input
                type="number"
                min={1}
                step={1}
                value={manual.amount}
                onChange={(e) => setManual((m) => ({ ...m, amount: Number(e.target.value) || 10 }))}
              />
            </label>
            <button type="submit" disabled={sending}>
              {sending ? 'Enviando…' : 'Enviar ordem'}
            </button>
          </form>
        </section>
      )}

      <section className="orders-card">
        <h2>Histórico de ordens</h2>
        {orders.length === 0 ? (
          <p className="empty">Nenhuma ordem ainda.</p>
        ) : (
          <ul className="orders-list">
            {orders.map((o) => (
              <li key={o.id}>
                <span className={`order-action ${o.action}`}>{o.action}</span>
                <span className="order-amount">{o.amount}</span>
                <span className="order-status">{o.status}</span>
                <span className="order-time">{new Date(o.created_at).toLocaleString()}</span>
                {o.strategy_source && <span className="order-source">{o.strategy_source}</span>}
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
