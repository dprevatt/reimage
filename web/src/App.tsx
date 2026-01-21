import { useState, useEffect, useCallback } from 'react';
import { Layout, Header, ProjectSidebar, ImageGrid, Editor } from './components';
import { FileUpload } from './components/FileUpload';
import * as api from './api/client';
import type { ImageFile, ProcessingOperation } from './types';

function App() {
  // Project state
  const [projects, setProjects] = useState<string[]>([]);
  const [selectedProject, setSelectedProject] = useState<string | null>(null);
  const [loadingProjects, setLoadingProjects] = useState(true);

  // Image state
  const [images, setImages] = useState<ImageFile[]>([]);
  const [selectedImages, setSelectedImages] = useState<string[]>([]);
  const [editingImage, setEditingImage] = useState<ImageFile | null>(null);
  const [processing, setProcessing] = useState(false);

  // Load projects on mount
  useEffect(() => {
    loadProjects();
  }, []);

  const loadProjects = async () => {
    setLoadingProjects(true);
    try {
      const projectList = await api.listProjects();
      setProjects(projectList);
    } catch (error) {
      console.error('Failed to load projects:', error);
    } finally {
      setLoadingProjects(false);
    }
  };

  const handleCreateProject = async (name: string) => {
    try {
      await api.createProject(name);
      await loadProjects();
      setSelectedProject(name);
    } catch (error) {
      console.error('Failed to create project:', error);
      alert('Failed to create project. It may already exist.');
    }
  };

  const handleSelectProject = async (name: string) => {
    setSelectedProject(name);
    setImages([]);
    setSelectedImages([]);
    setEditingImage(null);
    // In a real app, we'd load images from the project here
    // For now, images will be added via upload
  };

  const handleSelectImage = (path: string, multiSelect = false) => {
    if (multiSelect) {
      setSelectedImages((prev) =>
        prev.includes(path)
          ? prev.filter((p) => p !== path)
          : [...prev, path]
      );
    } else {
      setSelectedImages([path]);
    }
  };

  const handleOpenImage = (image: ImageFile) => {
    setEditingImage(image);
  };

  const handleCloseEditor = () => {
    setEditingImage(null);
  };

  const handleFilesUploaded = useCallback(async (files: File[]) => {
    if (!selectedProject) {
      alert('Please select or create a project first.');
      return;
    }

    for (const file of files) {
      try {
        const result = await api.uploadImageToProject(selectedProject, file);

        // Create a thumbnail URL from the file
        const thumbnail = URL.createObjectURL(file);

        setImages((prev) => [
          ...prev,
          {
            name: result.filename,
            path: result.path,
            thumbnail,
          },
        ]);
      } catch (error) {
        console.error('Failed to upload file:', error);
        alert(`Failed to upload ${file.name}`);
      }
    }
  }, [selectedProject]);

  const handleProcess = async (operation: ProcessingOperation) => {
    if (!editingImage) return;

    setProcessing(true);
    try {
      // For demo purposes, we'll show an alert
      // In a real app, we'd send the file to the API
      alert(`Processing: ${operation.type}\nOptions: ${JSON.stringify(operation.options || {})}`);

      // Here you would:
      // 1. Fetch the actual file from the path
      // 2. Send it to the appropriate API endpoint
      // 3. Save the result and update the UI
    } catch (error) {
      console.error('Processing failed:', error);
      alert('Processing failed. Please try again.');
    } finally {
      setProcessing(false);
    }
  };

  const renderContent = () => {
    if (editingImage) {
      return (
        <Editor
          image={editingImage}
          onClose={handleCloseEditor}
          onProcess={handleProcess}
          processing={processing}
        />
      );
    }

    if (!selectedProject) {
      return (
        <div className="flex flex-col items-center justify-center h-full text-gray-500">
          <svg
            className="w-24 h-24 mb-4 text-gray-300"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1.5}
              d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z"
            />
          </svg>
          <h3 className="text-lg font-medium text-gray-700 mb-2">
            No Project Selected
          </h3>
          <p className="text-sm">
            Select a project from the sidebar or create a new one to get started.
          </p>
        </div>
      );
    }

    return (
      <div className="flex flex-col h-full">
        <Header
          title={selectedProject}
          subtitle={`${images.length} image${images.length !== 1 ? 's' : ''}`}
          actions={
            selectedImages.length > 0 && (
              <span className="text-sm text-gray-500">
                {selectedImages.length} selected
              </span>
            )
          }
        />

        <div className="flex-1 overflow-y-auto">
          <FileUpload onFilesUploaded={handleFilesUploaded} />

          <ImageGrid
            images={images}
            selectedImages={selectedImages}
            onSelectImage={handleSelectImage}
            onOpenImage={handleOpenImage}
            emptyMessage="Drop images above or click to upload"
          />
        </div>
      </div>
    );
  };

  return (
    <Layout
      sidebar={
        <ProjectSidebar
          projects={projects}
          selectedProject={selectedProject}
          onSelectProject={handleSelectProject}
          onCreateProject={handleCreateProject}
          loading={loadingProjects}
        />
      }
    >
      {renderContent()}
    </Layout>
  );
}

export default App;
