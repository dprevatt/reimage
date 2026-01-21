interface HistoryEntry {
  id: string;
  timestamp: string;
  operation: string;
  description: string;
  thumbnail?: string;
  canRevert?: boolean;
}

interface HistoryTimelineProps {
  entries: HistoryEntry[];
  currentIndex: number;
  onRevertTo: (index: number) => void;
  onClear: () => void;
}

const operationIcons: Record<string, string> = {
  'upload': '📤',
  'convert': '🔄',
  'bg-remove': '✂️',
  'color-replace': '🎨',
  'grayscale': '⬛',
  'hue-shift': '🌈',
  'vectorize': '📐',
  'unknown': '📝',
};

export function HistoryTimeline({
  entries,
  currentIndex,
  onRevertTo,
  onClear,
}: HistoryTimelineProps) {
  if (entries.length === 0) {
    return (
      <div className="p-4 text-center text-gray-500">
        <svg
          className="w-12 h-12 mx-auto mb-2 text-gray-300"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={1.5}
            d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"
          />
        </svg>
        <p className="text-sm">No history yet</p>
        <p className="text-xs text-gray-400 mt-1">
          Operations will appear here
        </p>
      </div>
    );
  }

  const formatTime = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center justify-between px-4 py-2 border-b">
        <h4 className="text-sm font-medium text-gray-700">History</h4>
        <button
          onClick={onClear}
          className="text-xs text-gray-500 hover:text-red-500"
          title="Clear history"
        >
          Clear
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-2">
        <div className="relative">
          {/* Timeline line */}
          <div className="absolute left-4 top-2 bottom-2 w-0.5 bg-gray-200" />

          {/* Entries */}
          <div className="space-y-1">
            {entries.map((entry, index) => {
              const isCurrent = index === currentIndex;
              const isPast = index < currentIndex;
              const icon = operationIcons[entry.operation] || operationIcons.unknown;

              return (
                <div
                  key={entry.id}
                  className={`relative flex items-start gap-3 p-2 rounded-lg cursor-pointer transition-colors ${
                    isCurrent
                      ? 'bg-blue-50 border border-blue-200'
                      : isPast
                      ? 'opacity-60 hover:opacity-80'
                      : 'hover:bg-gray-50'
                  }`}
                  onClick={() => entry.canRevert !== false && onRevertTo(index)}
                >
                  {/* Timeline dot */}
                  <div
                    className={`relative z-10 w-8 h-8 rounded-full flex items-center justify-center text-sm ${
                      isCurrent
                        ? 'bg-blue-500 text-white'
                        : 'bg-white border-2 border-gray-300'
                    }`}
                  >
                    {icon}
                  </div>

                  {/* Content */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <span className={`text-sm font-medium ${isCurrent ? 'text-blue-700' : 'text-gray-700'}`}>
                        {entry.description}
                      </span>
                      {isCurrent && (
                        <span className="px-1.5 py-0.5 bg-blue-100 text-blue-700 text-xs rounded">
                          Current
                        </span>
                      )}
                    </div>
                    <span className="text-xs text-gray-400">
                      {formatTime(entry.timestamp)}
                    </span>
                  </div>

                  {/* Thumbnail */}
                  {entry.thumbnail && (
                    <div className="w-10 h-10 rounded overflow-hidden bg-gray-100 flex-shrink-0">
                      <img
                        src={entry.thumbnail}
                        alt=""
                        className="w-full h-full object-cover"
                      />
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Revert indicator */}
      {currentIndex < entries.length - 1 && (
        <div className="px-4 py-2 border-t bg-yellow-50 text-xs text-yellow-700">
          <span className="font-medium">Viewing older version.</span>{' '}
          <button
            onClick={() => onRevertTo(entries.length - 1)}
            className="text-yellow-800 underline hover:no-underline"
          >
            Go to latest
          </button>
        </div>
      )}
    </div>
  );
}
