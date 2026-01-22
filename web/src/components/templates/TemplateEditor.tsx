import { useState, useEffect } from 'react';
import * as api from '../../api/client';
import type { TemplateDetail } from '../../api/client';

interface TemplateEditorProps {
  templateId: string;
  onBack: () => void;
  onExport?: (blob: Blob, filename: string) => void;
}

type Customizations = Record<string, Record<string, string | number>>;

export function TemplateEditor({ templateId, onBack, onExport }: TemplateEditorProps) {
  const [template, setTemplate] = useState<TemplateDetail | null>(null);
  const [customizations, setCustomizations] = useState<Customizations>({});
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [rendering, setRendering] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Load template and initial preview
  useEffect(() => {
    async function load() {
      try {
        setLoading(true);

        const tmpl = await api.getTemplate(templateId);
        setTemplate(tmpl);

        // Initialize customizations from defaults
        const initial: Customizations = {};
        for (const layer of tmpl.layers) {
          if (layer.editable) {
            initial[layer.id] = {};
            for (const [key, prop] of Object.entries(layer.editable)) {
              if (prop.default != null) {
                initial[layer.id][key] = prop.default;
              }
            }
          }
        }
        setCustomizations(initial);
        setError(null);
        setLoading(false);

        // Load initial preview (separate try/catch so editor loads even if preview fails)
        try {
          const blob = await api.renderTemplate(templateId, 'svg', initial);
          const url = URL.createObjectURL(blob);
          setPreviewUrl(url);
        } catch {
          // Preview failure is non-critical, editor still usable
        }
      } catch (err) {
        const message = err instanceof Error ? err.message : String(err);
        setError(`Failed to load template: ${message}`);
        setLoading(false);
      }
    }
    load();
  }, [templateId]);

  // Update preview when customizations change (after initial load)
  useEffect(() => {
    if (!template || loading) return;

    let cancelled = false;
    async function updatePreview() {
      try {
        setRendering(true);
        const blob = await api.renderTemplate(templateId, 'svg', customizations);
        if (!cancelled) {
          const url = URL.createObjectURL(blob);
          setPreviewUrl((prev) => {
            if (prev) URL.revokeObjectURL(prev);
            return url;
          });
        }
      } catch {
        // Preview update failed, keep previous preview
      } finally {
        if (!cancelled) setRendering(false);
      }
    }
    updatePreview();

    return () => { cancelled = true; };
  }, [template, templateId, customizations, loading]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, []);

  const updateLayerProperty = (layerId: string, key: string, value: string | number) => {
    setCustomizations((prev) => ({
      ...prev,
      [layerId]: {
        ...(prev[layerId] || {}),
        [key]: value,
      },
    }));
  };

  const handleExport = async (format: 'png' | 'svg') => {
    if (!template) return;
    try {
      const blob = await api.renderTemplate(templateId, format, customizations, format === 'png' ? 2.0 : 1.0);
      const filename = `${template.name.toLowerCase().replace(/\s+/g, '-')}.${format}`;

      if (onExport) {
        onExport(blob, filename);
      } else {
        // Download directly
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        a.click();
        URL.revokeObjectURL(url);
      }
    } catch (err) {
      console.error('Export failed:', err);
      alert('Export failed. Please try again.');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-gray-500">Loading template...</div>
      </div>
    );
  }

  if (error || !template) {
    return (
      <div className="flex flex-col items-center justify-center h-full gap-4">
        <div className="text-red-500">{error || 'Template not found'}</div>
        <button onClick={onBack} className="text-blue-600 hover:underline">
          Back to Library
        </button>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between px-6 py-4 border-b bg-white">
        <div className="flex items-center gap-4">
          <button
            onClick={onBack}
            className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
            </svg>
          </button>
          <h2 className="text-lg font-semibold text-gray-800">{template.name}</h2>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => handleExport('svg')}
            className="px-4 py-2 text-sm border border-gray-300 rounded-lg hover:bg-gray-50"
          >
            Export SVG
          </button>
          <button
            onClick={() => handleExport('png')}
            className="px-4 py-2 text-sm bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Export PNG
          </button>
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 flex overflow-hidden">
        {/* Preview */}
        <div className="flex-1 bg-gray-100 p-6 flex items-center justify-center overflow-auto">
          <div
            className="bg-white shadow-lg"
            style={{
              width: Math.min(template.canvas.width, 800),
              aspectRatio: `${template.canvas.width} / ${template.canvas.height}`,
            }}
          >
            {previewUrl ? (
              <img
                src={previewUrl}
                alt="Template preview"
                className="w-full h-full object-contain"
              />
            ) : (
              <div className="w-full h-full flex items-center justify-center text-gray-400">
                {rendering ? 'Rendering...' : 'No preview'}
              </div>
            )}
          </div>
        </div>

        {/* Property Panel */}
        <div className="w-80 bg-white border-l overflow-y-auto">
          <div className="p-4">
            <h3 className="font-semibold text-gray-800 mb-4">Properties</h3>

            {template.layers.map((layer) => {
              if (!layer.editable || Object.keys(layer.editable).length === 0) {
                return null;
              }

              return (
                <div key={layer.id} className="mb-6">
                  <h4 className="text-sm font-medium text-gray-600 mb-3 capitalize">
                    {layer.id.replace(/-/g, ' ')}
                  </h4>

                  {Object.entries(layer.editable).map(([key, prop]) => (
                    <div key={key} className="mb-3">
                      <label className="block text-xs text-gray-500 mb-1 capitalize">
                        {key.replace(/([A-Z])/g, ' $1').trim()}
                      </label>

                      {prop.type === 'color' && (
                        <div className="flex gap-2">
                          <input
                            type="color"
                            value={String(customizations[layer.id]?.[key] || prop.default || '#000000')}
                            onChange={(e) => updateLayerProperty(layer.id, key, e.target.value)}
                            className="w-10 h-10 rounded cursor-pointer border"
                          />
                          <input
                            type="text"
                            value={String(customizations[layer.id]?.[key] || prop.default || '')}
                            onChange={(e) => updateLayerProperty(layer.id, key, e.target.value)}
                            className="flex-1 px-2 py-1 border rounded text-sm font-mono"
                          />
                        </div>
                      )}

                      {prop.type === 'text' && (
                        <input
                          type="text"
                          value={String(customizations[layer.id]?.[key] || prop.default || '')}
                          onChange={(e) => updateLayerProperty(layer.id, key, e.target.value)}
                          className="w-full px-3 py-2 border rounded-lg text-sm"
                        />
                      )}

                      {prop.type === 'number' && (
                        <div className="flex items-center gap-2">
                          <input
                            type="range"
                            min={prop.min || 0}
                            max={prop.max || 100}
                            value={Number(customizations[layer.id]?.[key] || prop.default || 0)}
                            onChange={(e) => updateLayerProperty(layer.id, key, Number(e.target.value))}
                            className="flex-1"
                          />
                          <span className="text-sm text-gray-600 w-12 text-right">
                            {customizations[layer.id]?.[key] || prop.default}
                          </span>
                        </div>
                      )}

                      {prop.type === 'select' && prop.options && (
                        <select
                          value={String(customizations[layer.id]?.[key] || prop.default || '')}
                          onChange={(e) => updateLayerProperty(layer.id, key, e.target.value)}
                          className="w-full px-3 py-2 border rounded-lg text-sm"
                        >
                          {prop.options.map((opt) => (
                            <option key={opt} value={opt}>{opt}</option>
                          ))}
                        </select>
                      )}
                    </div>
                  ))}
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
