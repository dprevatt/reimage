import { useState } from 'react';

type ExportFormat = 'png' | 'jpeg' | 'webp' | 'svg';
type ExportSize = 'original' | 'custom' | '16' | '32' | '64' | '128' | '256' | '512';

interface ExportSettings {
  format: ExportFormat;
  quality: number;
  size: ExportSize;
  customWidth?: number;
  customHeight?: number;
  maintainAspectRatio: boolean;
  includeBackground: boolean;
  backgroundColor: string;
}

interface ExportOptionsProps {
  onExport: (settings: ExportSettings) => void;
  onCancel: () => void;
  imageName?: string;
  isMultiple?: boolean;
  selectedCount?: number;
}

const defaultSettings: ExportSettings = {
  format: 'png',
  quality: 90,
  size: 'original',
  maintainAspectRatio: true,
  includeBackground: false,
  backgroundColor: '#FFFFFF',
};

const presetSizes: { value: ExportSize; label: string }[] = [
  { value: 'original', label: 'Original Size' },
  { value: '16', label: '16×16 (Favicon)' },
  { value: '32', label: '32×32' },
  { value: '64', label: '64×64' },
  { value: '128', label: '128×128' },
  { value: '256', label: '256×256' },
  { value: '512', label: '512×512' },
  { value: 'custom', label: 'Custom Size' },
];

export function ExportOptions({
  onExport,
  onCancel,
  imageName,
  isMultiple = false,
  selectedCount = 1,
}: ExportOptionsProps) {
  const [settings, setSettings] = useState<ExportSettings>(defaultSettings);

  const updateSettings = (updates: Partial<ExportSettings>) => {
    setSettings((prev) => ({ ...prev, ...updates }));
  };

  const handleExport = () => {
    onExport(settings);
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div className="bg-white rounded-xl shadow-xl w-full max-w-md mx-4">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b">
          <div>
            <h3 className="text-lg font-semibold text-gray-800">Export</h3>
            <p className="text-sm text-gray-500">
              {isMultiple
                ? `${selectedCount} images selected`
                : imageName || 'Image'}
            </p>
          </div>
          <button
            onClick={onCancel}
            className="p-1 text-gray-400 hover:text-gray-600 rounded"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {/* Content */}
        <div className="px-6 py-4 space-y-5">
          {/* Format */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Format
            </label>
            <div className="grid grid-cols-4 gap-2">
              {(['png', 'jpeg', 'webp', 'svg'] as ExportFormat[]).map((format) => (
                <button
                  key={format}
                  onClick={() => updateSettings({ format })}
                  className={`px-3 py-2 text-sm rounded-lg border transition-colors ${
                    settings.format === format
                      ? 'border-blue-500 bg-blue-50 text-blue-700'
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                >
                  {format.toUpperCase()}
                </button>
              ))}
            </div>
          </div>

          {/* Quality (for lossy formats) */}
          {['jpeg', 'webp'].includes(settings.format) && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Quality: {settings.quality}%
              </label>
              <input
                type="range"
                min="1"
                max="100"
                value={settings.quality}
                onChange={(e) => updateSettings({ quality: Number(e.target.value) })}
                className="w-full"
              />
              <div className="flex justify-between text-xs text-gray-400 mt-1">
                <span>Smaller file</span>
                <span>Higher quality</span>
              </div>
            </div>
          )}

          {/* Size */}
          {settings.format !== 'svg' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Size
              </label>
              <select
                value={settings.size}
                onChange={(e) => updateSettings({ size: e.target.value as ExportSize })}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
              >
                {presetSizes.map((size) => (
                  <option key={size.value} value={size.value}>
                    {size.label}
                  </option>
                ))}
              </select>

              {settings.size === 'custom' && (
                <div className="flex items-center gap-3 mt-3">
                  <input
                    type="number"
                    placeholder="Width"
                    value={settings.customWidth || ''}
                    onChange={(e) => updateSettings({ customWidth: Number(e.target.value) || undefined })}
                    className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm"
                  />
                  <span className="text-gray-400">×</span>
                  <input
                    type="number"
                    placeholder="Height"
                    value={settings.customHeight || ''}
                    onChange={(e) => updateSettings({ customHeight: Number(e.target.value) || undefined })}
                    className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm"
                  />
                </div>
              )}

              {settings.size !== 'original' && (
                <label className="flex items-center gap-2 mt-3 text-sm text-gray-600">
                  <input
                    type="checkbox"
                    checked={settings.maintainAspectRatio}
                    onChange={(e) => updateSettings({ maintainAspectRatio: e.target.checked })}
                    className="rounded border-gray-300"
                  />
                  Maintain aspect ratio
                </label>
              )}
            </div>
          )}

          {/* Background (for transparent images) */}
          {settings.format !== 'jpeg' && (
            <div>
              <label className="flex items-center gap-2 text-sm text-gray-600">
                <input
                  type="checkbox"
                  checked={settings.includeBackground}
                  onChange={(e) => updateSettings({ includeBackground: e.target.checked })}
                  className="rounded border-gray-300"
                />
                Add background color
              </label>

              {settings.includeBackground && (
                <div className="flex items-center gap-2 mt-2">
                  <input
                    type="color"
                    value={settings.backgroundColor}
                    onChange={(e) => updateSettings({ backgroundColor: e.target.value })}
                    className="w-10 h-10 rounded cursor-pointer"
                  />
                  <input
                    type="text"
                    value={settings.backgroundColor}
                    onChange={(e) => updateSettings({ backgroundColor: e.target.value })}
                    className="flex-1 px-3 py-1.5 border border-gray-300 rounded text-sm font-mono"
                  />
                </div>
              )}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="flex justify-end gap-3 px-6 py-4 border-t bg-gray-50 rounded-b-xl">
          <button
            onClick={onCancel}
            className="px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 rounded-lg"
          >
            Cancel
          </button>
          <button
            onClick={handleExport}
            className="px-4 py-2 text-sm bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Export {isMultiple ? `${selectedCount} images` : 'image'}
          </button>
        </div>
      </div>
    </div>
  );
}
