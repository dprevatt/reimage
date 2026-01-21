import axios from 'axios';
import type {
  Project,
  ProjectListResponse,
  ImageUploadResponse,
  ConvertOptions,
  ColorReplaceOptions,
  HueShiftOptions,
  VectorizeOptions,
  BackgroundRemoveOptions,
} from '../types';

const api = axios.create({
  baseURL: '/api',
});

// Health & Version
export const getHealth = () => api.get<{ status: string }>('/health');
export const getVersion = () => api.get<{ version: string }>('/version');

// Projects
export const listProjects = async (basePath?: string): Promise<string[]> => {
  const params = basePath ? { base_path: basePath } : {};
  const response = await api.get<ProjectListResponse>('/projects', { params });
  return response.data.projects;
};

export const createProject = async (name: string, basePath?: string): Promise<Project> => {
  const response = await api.post<Project>('/projects', {
    name,
    base_path: basePath,
  });
  return response.data;
};

export const getProject = async (name: string, basePath?: string): Promise<Project> => {
  const params = basePath ? { base_path: basePath } : {};
  const response = await api.get<Project>(`/projects/${name}`, { params });
  return response.data;
};

export const uploadImageToProject = async (
  projectName: string,
  file: File,
  basePath?: string
): Promise<ImageUploadResponse> => {
  const formData = new FormData();
  formData.append('file', file);

  const params = basePath ? `?base_path=${encodeURIComponent(basePath)}` : '';
  const response = await api.post<ImageUploadResponse>(
    `/projects/${projectName}/images${params}`,
    formData,
    {
      headers: { 'Content-Type': 'multipart/form-data' },
    }
  );
  return response.data;
};

// Image Processing
export const convertImage = async (
  file: File,
  options: ConvertOptions
): Promise<Blob> => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('format', options.format);
  if (options.quality !== undefined) {
    formData.append('quality', options.quality.toString());
  }

  const response = await api.post('/convert', formData, {
    responseType: 'blob',
  });
  return response.data;
};

export const removeBackground = async (
  file: File,
  options?: BackgroundRemoveOptions
): Promise<Blob> => {
  const formData = new FormData();
  formData.append('file', file);
  if (options?.model) {
    formData.append('model', options.model);
  }
  if (options?.return_confidence) {
    formData.append('return_confidence', 'true');
  }

  const response = await api.post('/bg/remove', formData, {
    responseType: 'blob',
  });
  return response.data;
};

export const replaceColor = async (
  file: File,
  options: ColorReplaceOptions
): Promise<Blob> => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('from_color', options.from_color);
  formData.append('to_color', options.to_color);
  if (options.tolerance !== undefined) {
    formData.append('tolerance', options.tolerance.toString());
  }

  const response = await api.post('/color/replace', formData, {
    responseType: 'blob',
  });
  return response.data;
};

export const toGrayscale = async (file: File): Promise<Blob> => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await api.post('/color/grayscale', formData, {
    responseType: 'blob',
  });
  return response.data;
};

export const shiftHue = async (
  file: File,
  options: HueShiftOptions
): Promise<Blob> => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('degrees', options.degrees.toString());

  const response = await api.post('/color/hue', formData, {
    responseType: 'blob',
  });
  return response.data;
};

export const vectorize = async (
  file: File,
  options?: VectorizeOptions
): Promise<Blob> => {
  const formData = new FormData();
  formData.append('file', file);
  if (options?.colors !== undefined) {
    formData.append('colors', options.colors.toString());
  }

  const response = await api.post('/vectorize', formData, {
    responseType: 'blob',
  });
  return response.data;
};

// Template types
export interface TemplateSummary {
  id: string;
  name: string;
  category: string;
  tags: string[];
}

export interface TemplateListResponse {
  templates: TemplateSummary[];
}

export interface CategoriesResponse {
  categories: string[];
}

// Template API functions
export async function listTemplates(category?: string): Promise<TemplateSummary[]> {
  const params = category ? { category } : {};
  const response = await api.get<TemplateListResponse>('/templates', { params });
  return response.data.templates;
}

export async function listCategories(): Promise<string[]> {
  const response = await api.get<CategoriesResponse>('/templates/categories');
  return response.data.categories;
}

export function getTemplatePreviewUrl(templateId: string): string {
  return `/api/templates/${templateId}/render`;
}

// Template detail types
export interface EditableProperty {
  type: string;
  default?: string | number;
  min?: number;
  max?: number;
  options?: string[];
}

export interface TemplateLayer {
  id: string;
  type: string;
  content: string;
  position: { x: number; y: number };
  size?: { width: number; height: number };
  style?: Record<string, string | number>;
  visible: boolean;
  editable?: Record<string, EditableProperty>;
}

export interface TemplateCanvas {
  width: number;
  height: number;
  background: string;
}

export interface TemplateDetail {
  id: string;
  name: string;
  category: string;
  tags: string[];
  canvas: TemplateCanvas;
  layers: TemplateLayer[];
}

export async function getTemplate(templateId: string): Promise<TemplateDetail> {
  const response = await api.get<TemplateDetail>(`/templates/${templateId}`);
  return response.data;
}

export async function renderTemplate(
  templateId: string,
  format: 'png' | 'svg',
  customizations: Record<string, Record<string, string | number>>,
  scale: number = 1.0
): Promise<Blob> {
  const response = await api.post(
    `/templates/${templateId}/render`,
    { format, customizations, scale },
    { responseType: 'blob' }
  );
  return response.data;
}

export default api;
