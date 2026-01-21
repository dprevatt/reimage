import { useState } from 'react';
import type { ProcessingOperation } from '../types';

interface BatchOperationsProps {
  selectedCount: number;
  onApplyBatch: (operation: ProcessingOperation) => Promise<void>;
  onClearSelection: () => void;
  processing?: boolean;
}

type QuickOperation = 'bg-remove' | 'grayscale' | 'convert-png' | 'convert-jpeg' | 'vectorize';

const quickOperations: { type: QuickOperation; name: string; icon: string }[] = [
  { type: 'bg-remove', name: 'Remove BG', icon: '✂️' },
  { type: 'grayscale', name: 'Grayscale', icon: '⬛' },
  { type: 'convert-png', name: 'To PNG', icon: '🖼️' },
  { type: 'convert-jpeg', name: 'To JPEG', icon: '📷' },
  { type: 'vectorize', name: 'Vectorize', icon: '📐' },
];

export function BatchOperations({
  selectedCount,
  onApplyBatch,
  onClearSelection,
  processing = false,
}: BatchOperationsProps) {
  const [showConfirm, setShowConfirm] = useState<QuickOperation | null>(null);

  if (selectedCount === 0) {
    return null;
  }

  const handleQuickOperation = async (type: QuickOperation) => {
    let operation: ProcessingOperation;

    switch (type) {
      case 'bg-remove':
        operation = { type: 'bg-remove' };
        break;
      case 'grayscale':
        operation = { type: 'grayscale' };
        break;
      case 'convert-png':
        operation = { type: 'convert', options: { format: 'png' } };
        break;
      case 'convert-jpeg':
        operation = { type: 'convert', options: { format: 'jpeg', quality: 85 } };
        break;
      case 'vectorize':
        operation = { type: 'vectorize', options: { colors: 6 } };
        break;
      default:
        return;
    }

    setShowConfirm(null);
    await onApplyBatch(operation);
  };

  return (
    <div className="fixed bottom-0 left-64 right-0 bg-white border-t shadow-lg px-6 py-4">
      <div className="flex items-center justify-between max-w-5xl mx-auto">
        <div className="flex items-center gap-4">
          <span className="text-sm font-medium text-gray-700">
            {selectedCount} image{selectedCount !== 1 ? 's' : ''} selected
          </span>
          <button
            onClick={onClearSelection}
            className="text-sm text-gray-500 hover:text-gray-700"
          >
            Clear selection
          </button>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-sm text-gray-500 mr-2">Quick actions:</span>
          {quickOperations.map((op) => (
            <div key={op.type} className="relative">
              {showConfirm === op.type ? (
                <div className="flex items-center gap-1 bg-yellow-50 border border-yellow-300 rounded-md px-2 py-1">
                  <span className="text-xs text-yellow-800">Apply to all?</span>
                  <button
                    onClick={() => handleQuickOperation(op.type)}
                    disabled={processing}
                    className="px-2 py-0.5 bg-yellow-500 text-white text-xs rounded hover:bg-yellow-600 disabled:bg-yellow-300"
                  >
                    Yes
                  </button>
                  <button
                    onClick={() => setShowConfirm(null)}
                    className="px-2 py-0.5 bg-gray-200 text-gray-700 text-xs rounded hover:bg-gray-300"
                  >
                    No
                  </button>
                </div>
              ) : (
                <button
                  onClick={() => setShowConfirm(op.type)}
                  disabled={processing}
                  className="flex items-center gap-1.5 px-3 py-1.5 bg-gray-100 text-gray-700 text-sm rounded-md hover:bg-gray-200 disabled:opacity-50 disabled:cursor-not-allowed"
                  title={op.name}
                >
                  <span>{op.icon}</span>
                  <span className="hidden sm:inline">{op.name}</span>
                </button>
              )}
            </div>
          ))}
        </div>
      </div>

      {processing && (
        <div className="absolute inset-0 bg-white/80 flex items-center justify-center">
          <div className="flex items-center gap-2 text-blue-600">
            <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
                fill="none"
              />
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
              />
            </svg>
            <span>Processing...</span>
          </div>
        </div>
      )}
    </div>
  );
}
