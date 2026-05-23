"use client";

import { useEffect, useState } from "react";
import { Save } from "lucide-react";
import { fetchSettings, updateSettings, isAdmin } from "@/lib/api";
import type { RuntimeSettings } from "@/types";

const PROVIDERS = ["openai", "azure", "anthropic", "local"];
const EMBEDDING_MODELS = [
  "all-MiniLM-L6-v2",
  "all-mpnet-base-v2",
  "multi-qa-MiniLM-L6-cos-v1",
];

export default function AdminPage() {
  const [cfg, setCfg] = useState<RuntimeSettings | null>(null);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState("");
  const [allowed, setAllowed] = useState(true);

  useEffect(() => {
    if (!isAdmin()) {
      setAllowed(false);
      return;
    }
    fetchSettings()
      .then((s) => setCfg(s))
      .catch(() => setError("Failed to load settings"));
  }, []);

  if (!allowed) {
    return (
      <div className="p-6">
        <p className="text-red-600">Admin access required.</p>
      </div>
    );
  }

  if (!cfg) {
    return <div className="p-6 text-gray-400">Loading settings…</div>;
  }

  async function handleSave() {
    if (!cfg) return;
    setSaving(true);
    setSaved(false);
    setError("");
    try {
      const updated = await updateSettings(cfg);
      setCfg(updated);
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
    } catch {
      setError("Failed to save settings");
    } finally {
      setSaving(false);
    }
  }

  function update(field: keyof RuntimeSettings, value: string | number) {
    setCfg((prev) => (prev ? { ...prev, [field]: value } : prev));
  }

  return (
    <div className="p-6 max-w-2xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-lg font-semibold text-gray-800">
            Admin Settings
          </h2>
          <p className="text-sm text-gray-500">
            Configure LLM, embedding, and retrieval parameters
          </p>
        </div>
        <button
          onClick={handleSave}
          disabled={saving}
          className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-50"
        >
          <Save size={16} />
          {saving ? "Saving…" : "Save"}
        </button>
      </div>

      {error && (
        <p className="text-sm text-red-600 bg-red-50 p-3 rounded-lg mb-4">
          {error}
        </p>
      )}
      {saved && (
        <p className="text-sm text-green-600 bg-green-50 p-3 rounded-lg mb-4">
          Settings saved
        </p>
      )}

      <div className="bg-white rounded-lg border p-6 space-y-5">
        <h3 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">
          LLM Configuration
        </h3>

        <div className="grid grid-cols-2 gap-4">
          <label className="block">
            <span className="text-sm text-gray-600">Provider</span>
            <select
              value={cfg.llm_provider}
              onChange={(e) => update("llm_provider", e.target.value)}
              className="mt-1 block w-full px-3 py-2 border rounded-md text-sm"
            >
              {PROVIDERS.map((p) => (
                <option key={p} value={p}>
                  {p}
                </option>
              ))}
            </select>
          </label>
          <label className="block">
            <span className="text-sm text-gray-600">Chat Model</span>
            <input
              value={cfg.chat_model}
              onChange={(e) => update("chat_model", e.target.value)}
              className="mt-1 block w-full px-3 py-2 border rounded-md text-sm"
            />
          </label>
        </div>

        <label className="block">
          <span className="text-sm text-gray-600">API Key</span>
          <input
            type="password"
            value={cfg.api_key}
            onChange={(e) => update("api_key", e.target.value)}
            placeholder="sk-..."
            className="mt-1 block w-full px-3 py-2 border rounded-md text-sm"
          />
        </label>

        <label className="block">
          <span className="text-sm text-gray-600">Temperature</span>
          <input
            type="number"
            min={0}
            max={2}
            step={0.1}
            value={cfg.temperature}
            onChange={(e) => update("temperature", parseFloat(e.target.value))}
            className="mt-1 block w-24 px-3 py-2 border rounded-md text-sm"
          />
        </label>

        <hr />
        <h3 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">
          Embedding & Retrieval
        </h3>

        <div className="grid grid-cols-2 gap-4">
          <label className="block">
            <span className="text-sm text-gray-600">Embedding Model</span>
            <select
              value={cfg.embedding_model}
              onChange={(e) => update("embedding_model", e.target.value)}
              className="mt-1 block w-full px-3 py-2 border rounded-md text-sm"
            >
              {EMBEDDING_MODELS.map((m) => (
                <option key={m} value={m}>
                  {m}
                </option>
              ))}
            </select>
          </label>
          <label className="block">
            <span className="text-sm text-gray-600">Top K Results</span>
            <input
              type="number"
              min={1}
              max={50}
              value={cfg.top_k}
              onChange={(e) => update("top_k", parseInt(e.target.value, 10))}
              className="mt-1 block w-24 px-3 py-2 border rounded-md text-sm"
            />
          </label>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <label className="block">
            <span className="text-sm text-gray-600">Chunk Size</span>
            <input
              type="number"
              min={100}
              max={4000}
              step={50}
              value={cfg.chunk_size}
              onChange={(e) =>
                update("chunk_size", parseInt(e.target.value, 10))
              }
              className="mt-1 block w-32 px-3 py-2 border rounded-md text-sm"
            />
          </label>
          <label className="block">
            <span className="text-sm text-gray-600">Chunk Overlap</span>
            <input
              type="number"
              min={0}
              max={500}
              step={10}
              value={cfg.chunk_overlap}
              onChange={(e) =>
                update("chunk_overlap", parseInt(e.target.value, 10))
              }
              className="mt-1 block w-32 px-3 py-2 border rounded-md text-sm"
            />
          </label>
        </div>

        <hr />
        <h3 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">
          Integrations
        </h3>
        <p className="text-sm text-gray-500">
          Optional connectors for Google Drive, ServiceNow, and Confluence are
          available. Configure credentials and trigger syncs via the API:
        </p>
        <pre className="text-xs bg-gray-50 p-3 rounded-md text-gray-600 overflow-x-auto">
          {`POST /api/admin/integrations/sync
{
  "connector": "gdrive",
  "config": {
    "folder_id": "...",
    "credentials_json": "..."
  }
}`}
        </pre>
      </div>
    </div>
  );
}
