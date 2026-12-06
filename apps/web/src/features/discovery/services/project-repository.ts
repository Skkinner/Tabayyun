import type { ApiResponse, ID } from '@/contracts/common';
import type { NewProjectInput, Project, ProjectRepository } from '@/contracts/project';
import { freshStages } from '../lib/project-stages';
import { DEMO_PROJECTS } from '../mocks';
import { apiFetch } from './discovery.api';
import { readJson, writeJson } from './storage';

const PROJECTS_KEY = 'talia-discovery:projects';

export function projectsDataSource(): 'mock' | 'api' {
  const value = process.env.NEXT_PUBLIC_DATA_SOURCE_PLATFORM ?? process.env.NEXT_PUBLIC_DATA_SOURCE ?? 'mock';
  return value === 'api' ? 'api' : 'mock';
}

async function unwrap<T>(pending: Promise<ApiResponse<T>>): Promise<T> {
  const response = await pending;
  if (!response.ok) throw new Error(`${response.error.code}: ${response.error.message}`);
  return response.data;
}

function loadProjects(): Project[] {
  const saved = readJson<Project[] | null>(PROJECTS_KEY, null);
  if (saved) return saved;
  const seeded = DEMO_PROJECTS.map((project) => ({ ...project }));
  writeJson(PROJECTS_KEY, seeded);
  return seeded;
}

function saveProjects(projects: Project[]): void {
  writeJson(PROJECTS_KEY, projects);
}

export const memoryProjectRepository: ProjectRepository = {
  async list() {
    return loadProjects().filter((project) => project.status !== 'archived');
  },
  async get(id: ID) {
    return loadProjects().find((project) => project.id === id);
  },
  async create(input: NewProjectInput) {
    const now = new Date().toISOString();
    const project: Project = {
      id: 'proj_' + Math.random().toString(16).slice(2, 10),
      ...input,
      status: 'draft',
      currentStage: 'interview',
      stages: freshStages(),
      createdAt: now,
      updatedAt: now,
    };
    saveProjects([...loadProjects(), project]);
    return project;
  },
  async update(id: ID, patch: Partial<Project>) {
    const projects = loadProjects();
    const index = projects.findIndex((project) => project.id === id);
    if (index < 0) throw new Error('NOT_FOUND: Project not found');
    const updated = { ...projects[index], ...patch, id, updatedAt: new Date().toISOString() };
    projects[index] = updated;
    saveProjects(projects);
    return updated;
  },
  async archive(id: ID) {
    await memoryProjectRepository.update(id, { status: 'archived' });
  },
  async remove(id: ID) {
    saveProjects(loadProjects().filter((project) => project.id !== id));
  },
};

export const apiProjectRepository: ProjectRepository = {
  async list() {
    return unwrap(apiFetch<Project[]>('/api/projects'));
  },
  async get(id: ID) {
    const response = await apiFetch<Project>(`/api/projects/${encodeURIComponent(id)}`);
    if (!response.ok && response.error.code === 'NOT_FOUND') return undefined;
    if (!response.ok) throw new Error(`${response.error.code}: ${response.error.message}`);
    return response.data;
  },
  async create(input: NewProjectInput) {
    return unwrap(apiFetch<Project>('/api/projects', { method: 'POST', body: JSON.stringify(input) }));
  },
  async update(id: ID, patch: Partial<Project>) {
    return unwrap(apiFetch<Project>(`/api/projects/${encodeURIComponent(id)}`, { method: 'PATCH', body: JSON.stringify(patch) }));
  },
  async archive(id: ID) {
    await apiProjectRepository.update(id, { status: 'archived' });
  },
  async remove(id: ID) {
    await unwrap(apiFetch<unknown>(`/api/projects/${encodeURIComponent(id)}`, { method: 'DELETE' }));
  },
};

export function getProjectRepository(): ProjectRepository {
  return projectsDataSource() === 'api' ? apiProjectRepository : memoryProjectRepository;
}
