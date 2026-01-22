import { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';

interface FileUploadProps {
  onFilesUploaded: (files: File[]) => void;
  accept?: Record<string, string[]>;
  maxFiles?: number;
  disabled?: boolean;
}

const defaultAccept = {
  'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg'],
};

export function FileUpload({
  onFilesUploaded,
  accept = defaultAccept,
  maxFiles = 50,
  disabled = false,
}: FileUploadProps) {
  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      if (acceptedFiles.length > 0) {
        onFilesUploaded(acceptedFiles);
      }
    },
    [onFilesUploaded]
  );

  const { getRootProps, getInputProps, isDragActive, isDragAccept, isDragReject } = useDropzone({
    onDrop,
    accept,
    maxFiles,
    disabled,
  });

  const getBorderColor = () => {
    if (isDragReject) return 'border-red-400 bg-red-50';
    if (isDragAccept) return 'border-green-400 bg-green-50';
    if (isDragActive) return 'border-blue-400 bg-blue-50';
    return 'border-gray-300 hover:border-gray-400';
  };

  return (
    <div className="p-4">
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${getBorderColor()} ${
          disabled ? 'opacity-50 cursor-not-allowed' : ''
        }`}
      >
        <input {...getInputProps()} />

        <div className="flex flex-col items-center">
          <svg
            className={`w-12 h-12 mb-3 ${
              isDragActive ? 'text-blue-500' : 'text-gray-400'
            }`}
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1.5}
              d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
            />
          </svg>

          {isDragActive ? (
            isDragReject ? (
              <p className="text-red-600 font-medium">
                Some files are not supported
              </p>
            ) : (
              <p className="text-blue-600 font-medium">
                Drop the files here...
              </p>
            )
          ) : (
            <>
              <p className="text-gray-700 font-medium mb-1">
                Drag & drop images here
              </p>
              <p className="text-sm text-gray-500">
                or click to select files
              </p>
              <p className="text-xs text-gray-400 mt-2">
                PNG, JPG, GIF, WebP, SVG (max {maxFiles} files)
              </p>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
