import { useState } from 'react';
import type { ImageFile, ProcessingOperation } from '../types';

interface EditorProps {
  image: ImageFile | null;
  onClose: () => void;
  onProcess: (operation: ProcessingOperation) => Promise<void>;
  processing?: boolean;
}

type ToolType = 'convert' | 'bg-remove' | 'color-replace' | 'grayscale' | 'hue-shift' | 'vectorize';

const tools: { type: ToolType; name: string; icon: string; description: string }[] = [
  { type: 'convert', name: 'Convert', icon: '🔄', description: 'Convert to different format' },
  { type: 'bg-remove', name: 'Remove BG', icon: '✂️', description: 'Remove background' },
  { type: 'color-replace', name: 'Replace Color', icon: '🎨', description: 'Replace a color' },
  { type: 'grayscale', name: 'Grayscale', icon: '⬛', description: 'Convert to grayscale' },
  { type: 'hue-shift', name: 'Shift Hue', icon: '🌈', description: 'Shift color hue' },
  { type: 'vectorize', name: 'Vectorize', icon: '📐', description: 'Convert to SVG' },
];

export function Editor({ image, onClose, onProcess, processing = false }: EditorProps) {
  const [selectedTool, setSelectedTool] = useState<ToolType | null>(null);
  const [convertFormat, setConvertFormat] = useState<'jpeg' | 'png' | 'webp'>('png');
  const [convertQuality, setConvertQuality] = useState(85);
  const [fromColor, setFromColor] = useState('#FF0000');
  const [toColor, setToColor] = useState('#00FF00');
  const [colorTolerance, setColorTolerance] = useState(30);
  const [hueDegrees, setHueDegrees] = useState(120);
  const [vectorColors, setVectorColors] = useState(6);

  if (!image) {
    return (
      <div className="flex items-center justify-center h-full text-gray-500">
        <p>Select an image to edit</p>
      </div>
    );
  }

  const handleApply = async () => {
    if (!selectedTool) return;

    let operation: ProcessingOperation;

    switch (selectedTool) {
      case 'convert':
        operation = {
          type: 'convert',
          options: { format: convertFormat, quality: convertQuality },
        };
        break;
      case 'bg-remove':
        operation = { type: 'bg-remove' };
        break;
      case 'color-replace':
        operation = {
          type: 'color-replace',
          options: { from_color: fromColor, to_color: toColor, tolerance: colorTolerance },
        };
        break;
      case 'grayscale':
        operation = { type: 'grayscale' };
        break;
      case 'hue-shift':
        operation = { type: 'hue-shift', options: { degrees: hueDegrees } };
        break;
      case 'vectorize':
        operation = { type: 'vectorize', options: { colors: vectorColors } };
        break;
      default:
        return;
    }

    await onProcess(operation);
  };

  const renderToolOptions = () => {
    switch (selectedTool) {
      case 'convert':
        return (
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Format
              </label>
              <select
                value={convertFormat}
                onChange={(e) => setConvertFormat(e.target.value as 'jpeg' | 'png' | 'webp')}
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
              >
                <option value="png">PNG</option>
                <option value="jpeg">JPEG</option>
                <option value="webp">WebP</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Quality: {convertQuality}%
              </label>
              <input
                type="range"
                min="1"
                max="100"
                value={convertQuality}
                onChange={(e) => setConvertQuality(Number(e.target.value))}
                className="w-full"
              />
            </div>
          </div>
        );

      case 'color-replace':
        return (
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                From Color
              </label>
              <input
                type="color"
                value={fromColor}
                onChange={(e) => setFromColor(e.target.value)}
                className="w-full h-10 cursor-pointer"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                To Color
              </label>
              <input
                type="color"
                value={toColor}
                onChange={(e) => setToColor(e.target.value)}
                className="w-full h-10 cursor-pointer"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Tolerance: {colorTolerance}
              </label>
              <input
                type="range"
                min="0"
                max="255"
                value={colorTolerance}
                onChange={(e) => setColorTolerance(Number(e.target.value))}
                className="w-full"
              />
            </div>
          </div>
        );

      case 'hue-shift':
        return (
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Degrees: {hueDegrees}°
              </label>
              <input
                type="range"
                min="0"
                max="360"
                value={hueDegrees}
                onChange={(e) => setHueDegrees(Number(e.target.value))}
                className="w-full"
              />
            </div>
          </div>
        );

      case 'vectorize':
        return (
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Colors: {vectorColors}
              </label>
              <input
                type="range"
                min="1"
                max="8"
                value={vectorColors}
                onChange={(e) => setVectorColors(Number(e.target.value))}
                className="w-full"
              />
            </div>
          </div>
        );

      case 'bg-remove':
      case 'grayscale':
        return (
          <p className="text-sm text-gray-500">
            Click "Apply" to process the image.
          </p>
        );

      default:
        return (
          <p className="text-sm text-gray-500">
            Select a tool from the toolbar above.
          </p>
        );
    }
  };

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b bg-white">
        <div className="flex items-center gap-3">
          <button
            onClick={onClose}
            className="p-1 hover:bg-gray-100 rounded"
            title="Back to grid"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
            </svg>
          </button>
          <h3 className="font-medium text-gray-800">{image.name}</h3>
        </div>
      </div>

      {/* Toolbar */}
      <div className="flex gap-2 px-4 py-3 border-b bg-gray-50 overflow-x-auto">
        {tools.map((tool) => (
          <button
            key={tool.type}
            onClick={() => setSelectedTool(tool.type)}
            className={`flex items-center gap-2 px-3 py-2 rounded-md text-sm whitespace-nowrap transition-colors ${
              selectedTool === tool.type
                ? 'bg-blue-100 text-blue-700'
                : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
            title={tool.description}
          >
            <span>{tool.icon}</span>
            <span>{tool.name}</span>
          </button>
        ))}
      </div>

      {/* Content */}
      <div className="flex-1 flex overflow-hidden">
        {/* Image Preview */}
        <div className="flex-1 flex items-center justify-center p-4 bg-gray-100">
          {image.thumbnail ? (
            <img
              src={image.thumbnail}
              alt={image.name}
              className="max-w-full max-h-full object-contain shadow-lg rounded"
            />
          ) : (
            <div className="text-gray-400">
              <svg className="w-24 h-24" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={1}
                  d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"
                />
              </svg>
            </div>
          )}
        </div>

        {/* Options Panel */}
        <div className="w-72 border-l bg-white p-4 overflow-y-auto">
          <h4 className="font-medium text-gray-800 mb-4">
            {selectedTool
              ? tools.find((t) => t.type === selectedTool)?.name
              : 'Tool Options'}
          </h4>
          {renderToolOptions()}

          {selectedTool && (
            <button
              onClick={handleApply}
              disabled={processing}
              className="w-full mt-6 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-blue-300 disabled:cursor-not-allowed"
            >
              {processing ? 'Processing...' : 'Apply'}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
