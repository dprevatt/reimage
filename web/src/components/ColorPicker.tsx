import { useState } from 'react';

interface ColorPickerProps {
  value: string;
  onChange: (color: string) => void;
  label?: string;
  showPalette?: boolean;
}

const defaultPalette = [
  '#FF0000', '#FF6B00', '#FFD600', '#00FF00', '#00D4FF', '#0066FF', '#9900FF', '#FF00FF',
  '#FFFFFF', '#CCCCCC', '#999999', '#666666', '#333333', '#000000', '#8B4513', '#FFE4C4',
];

export function ColorPicker({
  value,
  onChange,
  label,
  showPalette = true,
}: ColorPickerProps) {
  const [recentColors, setRecentColors] = useState<string[]>([]);

  const handleColorChange = (color: string) => {
    onChange(color);

    // Add to recent colors (avoid duplicates, keep last 8)
    setRecentColors((prev) => {
      const filtered = prev.filter((c) => c.toLowerCase() !== color.toLowerCase());
      return [color, ...filtered].slice(0, 8);
    });
  };

  return (
    <div className="space-y-3">
      {label && (
        <label className="block text-sm font-medium text-gray-700">
          {label}
        </label>
      )}

      {/* Main color input */}
      <div className="flex items-center gap-3">
        <div className="relative">
          <input
            type="color"
            value={value}
            onChange={(e) => handleColorChange(e.target.value)}
            className="w-12 h-12 cursor-pointer rounded border border-gray-300"
          />
        </div>
        <input
          type="text"
          value={value.toUpperCase()}
          onChange={(e) => {
            const val = e.target.value;
            if (/^#[0-9A-Fa-f]{0,6}$/.test(val)) {
              onChange(val);
            }
          }}
          onBlur={(e) => {
            const val = e.target.value;
            if (/^#[0-9A-Fa-f]{6}$/.test(val)) {
              handleColorChange(val);
            }
          }}
          className="w-24 px-2 py-1 border border-gray-300 rounded text-sm font-mono"
          placeholder="#000000"
        />
      </div>

      {showPalette && (
        <>
          {/* Default palette */}
          <div>
            <p className="text-xs text-gray-500 mb-2">Palette</p>
            <div className="flex flex-wrap gap-1">
              {defaultPalette.map((color) => (
                <button
                  key={color}
                  onClick={() => handleColorChange(color)}
                  className={`w-6 h-6 rounded border ${
                    value.toLowerCase() === color.toLowerCase()
                      ? 'border-blue-500 ring-2 ring-blue-200'
                      : 'border-gray-300 hover:border-gray-400'
                  }`}
                  style={{ backgroundColor: color }}
                  title={color}
                />
              ))}
            </div>
          </div>

          {/* Recent colors */}
          {recentColors.length > 0 && (
            <div>
              <p className="text-xs text-gray-500 mb-2">Recent</p>
              <div className="flex flex-wrap gap-1">
                {recentColors.map((color, index) => (
                  <button
                    key={`${color}-${index}`}
                    onClick={() => handleColorChange(color)}
                    className={`w-6 h-6 rounded border ${
                      value.toLowerCase() === color.toLowerCase()
                        ? 'border-blue-500 ring-2 ring-blue-200'
                        : 'border-gray-300 hover:border-gray-400'
                    }`}
                    style={{ backgroundColor: color }}
                    title={color}
                  />
                ))}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}

interface PaletteManagerProps {
  palettes: { id: string; name: string; colors: string[] }[];
  activePaletteId: string | null;
  onSelectPalette: (id: string) => void;
  onCreatePalette: (name: string, colors: string[]) => void;
  onDeletePalette: (id: string) => void;
}

export function PaletteManager({
  palettes,
  activePaletteId,
  onSelectPalette,
  onCreatePalette,
  onDeletePalette,
}: PaletteManagerProps) {
  const [isCreating, setIsCreating] = useState(false);
  const [newPaletteName, setNewPaletteName] = useState('');
  const [newPaletteColors, setNewPaletteColors] = useState<string[]>(['#FF0000', '#00FF00', '#0000FF']);

  const handleCreate = () => {
    if (newPaletteName.trim() && newPaletteColors.length > 0) {
      onCreatePalette(newPaletteName.trim(), newPaletteColors);
      setNewPaletteName('');
      setNewPaletteColors(['#FF0000', '#00FF00', '#0000FF']);
      setIsCreating(false);
    }
  };

  const addColorToNew = () => {
    if (newPaletteColors.length < 12) {
      setNewPaletteColors([...newPaletteColors, '#000000']);
    }
  };

  const removeColorFromNew = (index: number) => {
    if (newPaletteColors.length > 1) {
      setNewPaletteColors(newPaletteColors.filter((_, i) => i !== index));
    }
  };

  const updateColorInNew = (index: number, color: string) => {
    const updated = [...newPaletteColors];
    updated[index] = color;
    setNewPaletteColors(updated);
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h4 className="text-sm font-medium text-gray-700">Color Palettes</h4>
        <button
          onClick={() => setIsCreating(true)}
          className="text-sm text-blue-600 hover:text-blue-800"
        >
          + New Palette
        </button>
      </div>

      {isCreating && (
        <div className="p-3 bg-gray-50 rounded-lg space-y-3">
          <input
            type="text"
            value={newPaletteName}
            onChange={(e) => setNewPaletteName(e.target.value)}
            placeholder="Palette name"
            className="w-full px-3 py-1.5 border border-gray-300 rounded text-sm"
          />

          <div className="flex flex-wrap gap-2 items-center">
            {newPaletteColors.map((color, index) => (
              <div key={index} className="relative group">
                <input
                  type="color"
                  value={color}
                  onChange={(e) => updateColorInNew(index, e.target.value)}
                  className="w-8 h-8 cursor-pointer rounded border border-gray-300"
                />
                {newPaletteColors.length > 1 && (
                  <button
                    onClick={() => removeColorFromNew(index)}
                    className="absolute -top-1 -right-1 w-4 h-4 bg-red-500 text-white rounded-full text-xs opacity-0 group-hover:opacity-100 transition-opacity"
                  >
                    ×
                  </button>
                )}
              </div>
            ))}
            {newPaletteColors.length < 12 && (
              <button
                onClick={addColorToNew}
                className="w-8 h-8 border-2 border-dashed border-gray-300 rounded flex items-center justify-center text-gray-400 hover:border-gray-400 hover:text-gray-500"
              >
                +
              </button>
            )}
          </div>

          <div className="flex gap-2">
            <button
              onClick={handleCreate}
              className="flex-1 px-3 py-1.5 bg-blue-600 text-white text-sm rounded hover:bg-blue-700"
            >
              Save
            </button>
            <button
              onClick={() => setIsCreating(false)}
              className="flex-1 px-3 py-1.5 bg-gray-200 text-gray-700 text-sm rounded hover:bg-gray-300"
            >
              Cancel
            </button>
          </div>
        </div>
      )}

      {palettes.length === 0 && !isCreating ? (
        <p className="text-sm text-gray-500 text-center py-4">
          No palettes yet. Create one to save your favorite colors.
        </p>
      ) : (
        <div className="space-y-2">
          {palettes.map((palette) => (
            <div
              key={palette.id}
              className={`p-3 rounded-lg border cursor-pointer transition-colors ${
                activePaletteId === palette.id
                  ? 'border-blue-500 bg-blue-50'
                  : 'border-gray-200 hover:border-gray-300'
              }`}
              onClick={() => onSelectPalette(palette.id)}
            >
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-gray-700">
                  {palette.name}
                </span>
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    onDeletePalette(palette.id);
                  }}
                  className="text-gray-400 hover:text-red-500"
                  title="Delete palette"
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                  </svg>
                </button>
              </div>
              <div className="flex flex-wrap gap-1">
                {palette.colors.map((color, index) => (
                  <div
                    key={index}
                    className="w-6 h-6 rounded border border-gray-200"
                    style={{ backgroundColor: color }}
                    title={color}
                  />
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
