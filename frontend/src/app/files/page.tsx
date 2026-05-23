"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { Upload, Trash2, RefreshCw } from "lucide-react";
import {
  fetchDocuments,
  uploadFile,
  deleteDocument,
  reindexDocument,
} from "@/lib/api";
import type { DocumentMeta } from "@/types";

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function StatusBadge({ status }: { status: string }) {
  const colors: Record<string, string> = {
    ready: "bg-green-100 text-green-700",
    processing: "bg-yellow-100 text-yellow-700",
    error: "bg-red-100 text-red-700",
  };
  return (
    <span
      className={`text-xs px-2 py-0.5 rounded-full font-medium ${colors[status] || "bg-gray-100 text-gray-600"}`}
    >
      {status}
    </span>
  );
}

export default function FilesPage() {
  const [docs, setDocs] = useState<DocumentMeta[]>([]);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const fileRef = useRef<HTMLInputElement>(null);

  const load = useCallback(async () => {
    try {
      setDocs(await fetchDocuments());
    } catch {
      setError("Failed to load documents");
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function handleUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const files = e.target.files;
    if (!files?.length) return;
    setUploading(true);
    setError("");

    for (const file of Array.from(files)) {
      try {
        await uploadFile(file);
      } catch (err: unknown) {
        setError(
          `Upload failed for ${file.name}: ${err instanceof Error ? err.message : "unknown error"}`
        );
      }
    }

    setUploading(false);
    if (fileRef.current) fileRef.current.value = "";
    load();
  }

  async function handleDelete(id: string) {
    if (!confirm("Delete this document and all its chunks?")) return;
    try {
      await deleteDocument(id);
      load();
    } catch {
      setError("Delete failed");
    }
  }

  async function handleReindex(id: string) {
    try {
      await reindexDocument(id);
      load();
    } catch {
      setError("Re-index failed");
    }
  }

  return (
    <div className="p-6 max-w-5xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-lg font-semibold text-gray-800">
            File Management
          </h2>
          <p className="text-sm text-gray-500">
            Upload, manage, and re-index documents
          </p>
        </div>
        <label className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg text-sm font-medium cursor-pointer hover:bg-blue-700">
          <Upload size={16} />
          {uploading ? "Uploading…" : "Upload Files"}
          <input
            ref={fileRef}
            type="file"
            multiple
            accept=".pdf,.docx,.txt,.md"
            className="hidden"
            onChange={handleUpload}
            disabled={uploading}
          />
        </label>
      </div>

      {error && (
        <p className="text-sm text-red-600 bg-red-50 p-3 rounded-lg mb-4">
          {error}
        </p>
      )}

      <div className="bg-white rounded-lg border overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-gray-600 text-left">
            <tr>
              <th className="px-4 py-3 font-medium">File</th>
              <th className="px-4 py-3 font-medium">Source</th>
              <th className="px-4 py-3 font-medium">Size</th>
              <th className="px-4 py-3 font-medium">Chunks</th>
              <th className="px-4 py-3 font-medium">Status</th>
              <th className="px-4 py-3 font-medium">Uploaded</th>
              <th className="px-4 py-3 font-medium text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y">
            {docs.length === 0 && (
              <tr>
                <td
                  colSpan={7}
                  className="px-4 py-8 text-center text-gray-400"
                >
                  No documents uploaded yet
                </td>
              </tr>
            )}
            {docs.map((doc) => (
              <tr key={doc.id} className="hover:bg-gray-50">
                <td className="px-4 py-3 font-medium text-gray-800">
                  {doc.filename}
                </td>
                <td className="px-4 py-3 text-gray-500">{doc.source}</td>
                <td className="px-4 py-3 text-gray-500">
                  {formatBytes(doc.size_bytes)}
                </td>
                <td className="px-4 py-3 text-gray-500">{doc.chunk_count}</td>
                <td className="px-4 py-3">
                  <StatusBadge status={doc.status} />
                </td>
                <td className="px-4 py-3 text-gray-500 text-xs">
                  {new Date(doc.uploaded_at).toLocaleString()}
                </td>
                <td className="px-4 py-3 text-right space-x-2">
                  <button
                    onClick={() => handleReindex(doc.id)}
                    className="p-1 text-gray-400 hover:text-blue-600"
                    title="Re-index"
                  >
                    <RefreshCw size={15} />
                  </button>
                  <button
                    onClick={() => handleDelete(doc.id)}
                    className="p-1 text-gray-400 hover:text-red-600"
                    title="Delete"
                  >
                    <Trash2 size={15} />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
