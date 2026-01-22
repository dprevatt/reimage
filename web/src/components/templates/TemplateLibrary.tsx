import { useState, useEffect } from 'react';
import * as api from '../../api/client';
import type { TemplateSummary } from '../../api/client';

interface TemplateLibraryProps {
  onSelectTemplate: (templateId: string) => void;
}

export function TemplateLibrary({ onSelectTemplate }: TemplateLibraryProps) {
  const [templates, setTemplates] = useState<TemplateSummary[]>([]);
  const [categories, setCategories] = useState<string[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [previews, setPreviews] = useState<Record<string, string>>({});

  useEffect(() => {
    async function loadData() {
      try {
        setLoading(true);
        const [cats, tmpl] = await Promise.all([
          api.listCategories(),
          api.listTemplates(selectedCategory || undefined),
        ]);
        setCategories(cats);
        setTemplates(tmpl);
        setError(null);
      } catch (err) {
        setError('Failed to load templates');
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, [selectedCategory]);

  // Load previews for all templates
  useEffect(() => {
    async function loadPreviews() {
      const newPreviews: Record<string, string> = {};
      for (const template of templates) {
        try {
          const blob = await api.renderTemplate(template.id, 'svg', {});
          newPreviews[template.id] = URL.createObjectURL(blob);
        } catch {
          // Preview load failed, will show loading placeholder
        }
      }
      setPreviews((prev) => {
        // Revoke old URLs
        Object.values(prev).forEach((url) => URL.revokeObjectURL(url));
        return newPreviews;
      });
    }
    if (templates.length > 0) {
      loadPreviews();
    }
    return () => {
      // Cleanup on unmount
      Object.values(previews).forEach((url) => URL.revokeObjectURL(url));
    };
  }, [templates]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading templates...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-red-500">{error}</div>
      </div>
    );
  }

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">Template Library</h2>

      {/* Category Filter */}
      <div className="flex gap-2 mb-6 flex-wrap">
        <button
          onClick={() => setSelectedCategory(null)}
          className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
            selectedCategory === null
              ? 'bg-blue-600 text-white'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          }`}
        >
          All
        </button>
        {categories.map((category) => (
          <button
            key={category}
            onClick={() => setSelectedCategory(category)}
            className={`px-4 py-2 rounded-lg text-sm font-medium capitalize transition-colors ${
              selectedCategory === category
                ? 'bg-blue-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            {category}
          </button>
        ))}
      </div>

      {/* Template Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
        {templates.map((template) => (
          <button
            key={template.id}
            onClick={() => onSelectTemplate(template.id)}
            className="group bg-white rounded-xl border border-gray-200 overflow-hidden hover:border-blue-500 hover:shadow-lg transition-all text-left"
          >
            {/* Preview */}
            <div className="aspect-video bg-gray-100 flex items-center justify-center overflow-hidden">
              {previews[template.id] ? (
                <img
                  src={previews[template.id]}
                  alt={template.name}
                  className="w-full h-full object-contain"
                />
              ) : (
                <span className="text-gray-400 text-sm">Loading...</span>
              )}
            </div>

            {/* Info */}
            <div className="p-3">
              <h3 className="font-medium text-gray-800 group-hover:text-blue-600 transition-colors">
                {template.name}
              </h3>
              <p className="text-xs text-gray-500 capitalize mt-1">
                {template.category}
              </p>
              {template.tags.length > 0 && (
                <div className="flex gap-1 mt-2 flex-wrap">
                  {template.tags.slice(0, 3).map((tag) => (
                    <span
                      key={tag}
                      className="px-2 py-0.5 bg-gray-100 text-gray-600 text-xs rounded"
                    >
                      {tag}
                    </span>
                  ))}
                </div>
              )}
            </div>
          </button>
        ))}
      </div>

      {templates.length === 0 && (
        <div className="text-center py-12 text-gray-500">
          No templates found in this category.
        </div>
      )}
    </div>
  );
}
