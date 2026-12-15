/**
 * FreeLLM Gateway - Frontend Dashboard
 * Unified React interface for multiple LLM providers
 */

import React, { useState, useEffect } from 'react';
import './App.css';

const API_BASE_URL = import.meta.env.REACT_APP_API_URL || 'http://localhost:8000';

const Providers = {
  OPENAI: { id: 'openai', name: 'OpenAI', models: ['gpt-3.5-turbo', 'gpt-4'] },
  ANTHROPIC: { id: 'anthropic', name: 'Anthropic', models: ['claude-3-haiku', 'claude-3-sonnet', 'claude-3-opus'] },
  HUGGINGFACE: { id: 'huggingface', name: 'HuggingFace', models: ['Llama-2-7b-chat', 'Mistral-7B-Instruct', 'Zephyr-7B'] },
  LOCAL: { id: 'local', name: 'Local', models: ['local-model'] }
};

function App() {
  const [selectedProvider, setSelectedProvider] = useState('openai');
  const [selectedModel, setSelectedModel] = useState(null);
  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'Hello! I\'m your AI assistant powered by multiple LLM providers. Select a provider and model to chat!' }
  ]);
  const [userInput, setUserInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [showStats, setShowStats] = useState(false);
  const [stats, setStats] = useState(null);
  const [error, setError] = useState(null);
  const [providerHealth, setProviderHealth] = useState({});

  // Initialize model selection from selected provider
  useEffect(() => {
    setSelectedModel(Providers[selectedProvider].models[0]);
  }, [selectedProvider]);

  // Check provider health
  useEffect(() => {
    checkProviderHealth(selectedProvider);
  }, [selectedProvider]);

  const checkProviderHealth = async (providerId) => {
    try {
      const response = await fetch(`${API_BASE_URL}/health-check/${providerId}`);
      const data = await response.json();
      setProviderHealth(prev => ({ ...prev, [providerId]: data }));
    } catch (err) {
      setProviderHealth(prev => ({ ...prev, [providerId]: { status: 'unhealthy' } }));
    }
  };

  const calculateTokens = (text) => {
    return Math.ceil(text.length / 4); // Approximation
  };

  const sendMessage = async () => {
    if (!userInput.trim() || isLoading) return;

    const newMessage = { role: 'user', content: userInput };
    setMessages(prev => [...prev, newMessage]);
    setUserInput('');
    setIsLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          provider: selectedProvider,
          model: selectedModel,
          messages: [...messages, newMessage],
          temperature: 0.7,
          max_tokens: 1000
        })
      });

      if (!response.ok) {
        throw new Error('Failed to get response');
      }

      const data = await response.json();
      setMessages(prev => [...prev, { role: 'assistant', content: data.content }]);
    } catch (err) {
      setError(err.message);
      setMessages(prev => [...prev, { role: 'system', content: `Error: ${err.message}` }]);
    } finally {
      setIsLoading(false);
    }
  };

  const loadStats = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/stats`, {
        headers: { 'X-API-Key': 'dev-key-123' }
      });
      const data = await response.json();
      setStats(data.summary);
    } catch (err) {
      setError('Failed to load stats. Make sure admin API key is set.');
    }
  };

  const getHealthStatusColor = (status) => {
    if (status === 'healthy') return '#28a745';
    if (status === 'unhealthy') return '#dc3545';
    return '#ffc107';
  };

  return (
    <div className="app-container">
      <header className="header">
        <h1>🚀 FreeLLM Gateway</h1>
        <p>Unified API for OpenAI · Anthropic · HuggingFace · Local Models</p>
      </header>

      <div className="content">
        {/* Left Sidebar - Controls */}
        <aside>
          <div className="card">
            <h2 style={{ marginTop: 0 }}>📡 Provider Selection</h2>

            <div className="provider-grid">
              {Object.entries(Providers).map(([key, provider]) => (
                <div
                  key={key}
                  className={`provider-card ${selectedProvider === key ? 'selected' : ''}`}
                  onClick={() => setSelectedProvider(key)}
                >
                  <div className="provider-label">{provider.name}</div>
                  <div className="provider-models">{provider.models[0]}</div>
                  {providerHealth[provider.id] && (
                    <div style={{
                      fontSize: '0.75rem',
                      marginTop: '4px',
                      color: getHealthStatusColor(providerHealth[provider.id].status)
                    }}>
                      {providerHealth[provider.id].status}
                    </div>
                  )}
                </div>
              ))}
            </div>

            <div className="form-group" style={{ marginTop: '20px' }}>
              <label>Model</label>
              <select
                className="form-control model-select"
                value={selectedModel}
                onChange={(e) => setSelectedModel(e.target.value)}
              >
                {Providers[selectedProvider].models.map(model => (
                  <option key={model} value={model}>{model}</option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <button className="btn btn-primary" onClick={loadStats} disabled={showStats}>
                {showStats ? '📊 Refresh Stats' : '📊 View Usage Stats'}
              </button>
            </div>
          </div>
        </aside>

        {/* Right Main Area - Chat */}
        <main>
          <div className="card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
              <h2 style={{ marginTop: 0 }}>💬 Chat Interface</h2>
              <div style={{ fontSize: '0.85rem', color: '#666' }}>
                {selectedModel} · {selectedProvider}
              </div>
            </div>

            {/* Stats Panel */}
            {showStats && stats && (
              <div className="stats-container">
                <div className="stat-card">
                  <div className="stat-value">{stats.total_requests}</div>
                  <div className="stat-label">Total Requests</div>
                </div>
                <div className="stat-card">
                  <div className="stat-value">{stats.total_tokens?.toLocaleString()}</div>
                  <div className="stat-label">Total Tokens</div>
                </div>
                {Object.entries(stats.providers || {}).map(([provider, count]) => (
                  <div key={provider} className="stat-card">
                    <div className="stat-value">{count}</div>
                    <div className="stat-label">{provider}</div>
                  </div>
                ))}
              </div>
            )}

            {/* Messages */}
            <div className="chat-container">
              {messages.map((msg, idx) => (
                <div key={idx} className={`message ${msg.role}`}>
                  <div className="message-content">{msg.content}</div>
                </div>
              ))}
              {isLoading && (
                <div className="spinner" />
              )}
              {error && (
                <div className="message-error">
                  ⚠️ {error}
                </div>
              )}
            </div>

            {/* Input */}
            <div className="query-input-container">
              <textarea
                className="query-textarea"
                placeholder="Type your message here..."
                value={userInput}
                onChange={(e) => setUserInput(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && (e.shiftKey || sendMessage())}
                disabled={isLoading}
              />
              <button
                className="btn btn-primary"
                onClick={sendMessage}
                disabled={!userInput.trim() || isLoading}
                style={{ marginTop: '12px' }}
              >
                {isLoading ? '⏳ Thinking...' : 'Send Message'}
              </button>
            </div>
          </div>
        </main>
      </div>

      <footer className="footer">
        <p>Built with FastAPI · React · Open Source Contribution</p>
        <p style={{ fontSize: '0.9rem', opacity: 0.8, marginTop: '8px' }}>
          {providerHealth[selectedProvider]?.status === 'healthy' ? '✓ Provider Healthy' : '⚠️ Provider Unhealthy'}
        </p>
      </footer>
    </div>
  );
}

export default App;
