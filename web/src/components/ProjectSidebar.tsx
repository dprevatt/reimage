import { useState } from 'react';

interface ProjectSidebarProps {
  projects: string[];
  selectedProject: string | null;
  onSelectProject: (name: string) => void;
  onCreateProject: (name: string) => void;
  loading?: boolean;
}

export function ProjectSidebar({
  projects,
  selectedProject,
  onSelectProject,
  onCreateProject,
  loading = false,
}: ProjectSidebarProps) {
  const [isCreating, setIsCreating] = useState(false);
  const [newProjectName, setNewProjectName] = useState('');

  const handleCreate = () => {
    if (newProjectName.trim()) {
      onCreateProject(newProjectName.trim());
      setNewProjectName('');
      setIsCreating(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleCreate();
    } else if (e.key === 'Escape') {
      setIsCreating(false);
      setNewProjectName('');
    }
  };

  return (
    <div className="p-4">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-medium text-gray-500 uppercase tracking-wider">
          Projects
        </h3>
        <button
          onClick={() => setIsCreating(true)}
          className="text-blue-600 hover:text-blue-800 text-sm font-medium"
          title="Create new project"
        >
          + New
        </button>
      </div>

      {isCreating && (
        <div className="mb-3">
          <input
            type="text"
            value={newProjectName}
            onChange={(e) => setNewProjectName(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Project name..."
            className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            autoFocus
          />
          <div className="flex gap-2 mt-2">
            <button
              onClick={handleCreate}
              className="flex-1 px-3 py-1.5 bg-blue-600 text-white text-sm rounded-md hover:bg-blue-700"
            >
              Create
            </button>
            <button
              onClick={() => {
                setIsCreating(false);
                setNewProjectName('');
              }}
              className="flex-1 px-3 py-1.5 bg-gray-200 text-gray-700 text-sm rounded-md hover:bg-gray-300"
            >
              Cancel
            </button>
          </div>
        </div>
      )}

      {loading ? (
        <div className="text-sm text-gray-500 py-4 text-center">
          Loading projects...
        </div>
      ) : projects.length === 0 ? (
        <div className="text-sm text-gray-500 py-4 text-center">
          No projects yet.
          <br />
          <button
            onClick={() => setIsCreating(true)}
            className="text-blue-600 hover:text-blue-800 mt-2"
          >
            Create your first project
          </button>
        </div>
      ) : (
        <ul className="space-y-1">
          {projects.map((project) => (
            <li key={project}>
              <button
                onClick={() => onSelectProject(project)}
                className={`w-full text-left px-3 py-2 rounded-md text-sm transition-colors ${
                  selectedProject === project
                    ? 'bg-blue-100 text-blue-700 font-medium'
                    : 'text-gray-700 hover:bg-gray-100'
                }`}
              >
                <span className="flex items-center gap-2">
                  <svg
                    className="w-4 h-4"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z"
                    />
                  </svg>
                  {project}
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
