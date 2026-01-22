import { useState } from 'react';
import type { ImageFile } from '../types';

interface ImageGridProps {
  images: ImageFile[];
  selectedImages: string[];
  onSelectImage: (path: string, multiSelect?: boolean) => void;
  onOpenImage: (image: ImageFile) => void;
  emptyMessage?: string;
}

export function ImageGrid({
  images,
  selectedImages,
  onSelectImage,
  onOpenImage,
  emptyMessage = 'No images in this project',
}: ImageGridProps) {
  const [hoveredImage, setHoveredImage] = useState<string | null>(null);

  if (images.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-64 text-gray-500">
        <svg
          className="w-16 h-16 mb-4 text-gray-300"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={1.5}
            d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"
          />
        </svg>
        <p className="text-sm">{emptyMessage}</p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6 gap-4 p-4">
      {images.map((image) => {
        const isSelected = selectedImages.includes(image.path);
        const isHovered = hoveredImage === image.path;

        return (
          <div
            key={image.path}
            className={`relative group cursor-pointer rounded-lg overflow-hidden border-2 transition-all ${
              isSelected
                ? 'border-blue-500 ring-2 ring-blue-200'
                : 'border-transparent hover:border-gray-300'
            }`}
            onClick={(e) => onSelectImage(image.path, e.shiftKey || e.ctrlKey || e.metaKey)}
            onDoubleClick={() => onOpenImage(image)}
            onMouseEnter={() => setHoveredImage(image.path)}
            onMouseLeave={() => setHoveredImage(null)}
          >
            {/* Checkbox for selection */}
            <div
              className={`absolute top-2 left-2 z-10 transition-opacity ${
                isSelected || isHovered ? 'opacity-100' : 'opacity-0 group-hover:opacity-100'
              }`}
            >
              <div
                className={`w-5 h-5 rounded border-2 flex items-center justify-center ${
                  isSelected
                    ? 'bg-blue-500 border-blue-500'
                    : 'bg-white/80 border-gray-400'
                }`}
              >
                {isSelected && (
                  <svg
                    className="w-3 h-3 text-white"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={3}
                      d="M5 13l4 4L19 7"
                    />
                  </svg>
                )}
              </div>
            </div>

            {/* Image */}
            <div className="aspect-square bg-gray-100">
              {image.thumbnail ? (
                <img
                  src={image.thumbnail}
                  alt={image.name}
                  className="w-full h-full object-contain"
                />
              ) : (
                <div className="w-full h-full flex items-center justify-center text-gray-400">
                  <svg
                    className="w-12 h-12"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={1.5}
                      d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"
                    />
                  </svg>
                </div>
              )}
            </div>

            {/* Image name */}
            <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/70 to-transparent p-2">
              <p className="text-xs text-white truncate" title={image.name}>
                {image.name}
              </p>
            </div>
          </div>
        );
      })}
    </div>
  );
}
