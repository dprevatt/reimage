export interface Project {
  name: string;
  path: string;
  created_at: string;
  palette_id: string | null;
}

export interface ProjectListResponse {
  projects: string[];
}

export interface ImageUploadResponse {
  path: string;
  filename: string;
}

export interface ConvertOptions {
  format: 'jpeg' | 'png' | 'webp' | 'gif';
  quality?: number;
}

export interface ColorReplaceOptions {
  from_color: string;
  to_color: string;
  tolerance?: number;
}

export interface HueShiftOptions {
  degrees: number;
}

export interface VectorizeOptions {
  colors?: number;
}

export interface BackgroundRemoveOptions {
  model?: 'u2net' | 'u2netp' | 'u2net_human_seg' | 'isnet-general-use';
  return_confidence?: boolean;
}

export interface ProcessingOperation {
  type: 'convert' | 'bg-remove' | 'color-replace' | 'grayscale' | 'hue-shift' | 'vectorize';
  options?: ConvertOptions | ColorReplaceOptions | HueShiftOptions | VectorizeOptions | BackgroundRemoveOptions;
}

export interface ImageFile {
  name: string;
  path: string;
  thumbnail?: string;
  selected?: boolean;
}
