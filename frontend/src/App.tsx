import {
  BarChart3,
  BookOpen,
  CirclePlay,
  Clapperboard,
  Download,
  Film,
  FolderOpen,
  Headphones,
  ImagePlus,
  Languages,
  LayoutGrid,
  ListVideo,
  Mic,
  Music2,
  PanelLeftOpen,
  Play,
  Plus,
  Save,
  Search,
  Settings,
  Sparkles,
  Star,
  TrendingUp,
  User,
  Wand2,
  Video
} from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import type { FormEvent } from 'react';
import IslamicStoryMaker, { type IslamicScene } from './IslamicStoryMaker';

const API_BASE = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');

type PageKey =
  | 'islamic'
  | 'create'
  | 'videos'
  | 'templates'
  | 'voices'
  | 'stock'
  | 'brand'
  | 'settings'
  | 'profile';

type ModeKey = 'text' | 'url' | 'blog';

type Project = {
  id: number;
  name: string;
  status: 'Draft' | 'Queued' | 'Processing' | 'Completed' | 'Failed';
  date?: string;
  duration?: string;
  format?: string;
};

type Scene = {
  id: number;
  title: string;
  duration: number;
  visual: string;
  caption: string;
};

const navItems: { key: PageKey; label: string; icon: any }[] = [
  { key: 'islamic', label: 'Islamic Story Maker', icon: BookOpen },
  { key: 'create', label: 'Create Video', icon: Plus },
  { key: 'videos', label: 'My Videos', icon: Film },
  { key: 'templates', label: 'Templates', icon: LayoutGrid },
  { key: 'voices', label: 'AI Voices', icon: Mic },
  { key: 'stock', label: 'Stock Media', icon: ImagePlus },
  { key: 'brand', label: 'Brand Kit', icon: Sparkles },
  { key: 'settings', label: 'Settings', icon: Settings },
  { key: 'profile', label: 'User Profile', icon: User }
];

const initialScenes: Scene[] = [
  { id: 1, title: 'Opening Hook', duration: 4, visual: 'Futuristic city skyline', caption: 'Turn your ideas into videos.' },
  { id: 2, title: 'Problem Story', duration: 6, visual: 'Man using laptop', caption: 'Content teams move fast.' },
  { id: 3, title: 'Product Showcase', duration: 7, visual: 'Dashboard mockup', caption: 'Generate scenes with AI magic.' },
  { id: 4, title: 'Final CTA', duration: 5, visual: 'Camera close-up', caption: 'Export in MP4 and share.' }
];

const voices = [
  { name: 'Nadia', lang: 'Bengali', style: 'Warm', active: true },
  { name: 'Arif', lang: 'English', style: 'Professional', active: false },
  { name: 'Sadia', lang: 'Bengali', style: 'Energetic', active: false },
  { name: 'Daniel', lang: 'English', style: 'Narrator', active: false }
];

const templates = [
  'Product Promo', 'Startup Story', 'Educational Reel', 'Social Ads', 'Corporate Update', 'Podcast Visuals'
];

const formatStyle = {
  Draft: 'bg-sky-100 text-sky-700',
  Queued: 'bg-slate-100 text-slate-700',
  Processing: 'bg-amber-100 text-amber-700',
  Completed: 'bg-emerald-100 text-emerald-700',
  Failed: 'bg-rose-100 text-rose-700'
};

function App() {
  const [accessToken, setAccessToken] = useState<string | null>(() => localStorage.getItem('access_token'));
  const [userEmail, setUserEmail] = useState(() => localStorage.getItem('user_email') || '');
  const [authMode, setAuthMode] = useState<'signin' | 'signup' | 'forgot' | 'reset'>('signin');
  const [authBusy, setAuthBusy] = useState(false);
  const [authError, setAuthError] = useState('');
  const [authEmail, setAuthEmail] = useState('');
  const [authPassword, setAuthPassword] = useState('');
  const [resetToken, setResetToken] = useState('');
  const [activePage, setActivePage] = useState<PageKey>('create');
  const [activeMode, setActiveMode] = useState<ModeKey>('text');
  const [projectRows, setProjectRows] = useState<Project[]>([]);
  const [scenes, setScenes] = useState<Scene[]>(initialScenes);
  const [currentProjectId, setCurrentProjectId] = useState<number | null>(null);
  const [renderStatus, setRenderStatus] = useState('Ready');
  const [renderProgress, setRenderProgress] = useState(0);
  const [downloadPath, setDownloadPath] = useState('');
  const [busy, setBusy] = useState(false);
  const [productionError, setProductionError] = useState('');
  const [language, setLanguage] = useState('English');
  const [voiceName, setVoiceName] = useState('default');
  const [aspectRatio, setAspectRatio] = useState('16:9');
  const [exportQuality, setExportQuality] = useState('720p');
  const [script, setScript] = useState(
    'Build a high-converting product story for a modern AI video studio. Highlight the workflow, the team, and the final call to action.'
  );

  const characterCount = useMemo(() => script.length, [script]);

  const apiFetch = async (url: string, init: RequestInit = {}) => {
    const headers = new Headers(init.headers);
    if (accessToken) headers.set('Authorization', `Bearer ${accessToken}`);
    const response = await fetch(url, { ...init, headers });
    if (response.status === 401 && accessToken) {
      localStorage.removeItem('access_token');
      localStorage.removeItem('user_email');
      setAccessToken(null);
      setUserEmail('');
    }
    return response;
  };

  const submitAuth = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setAuthBusy(true);
    setAuthError('');
    try {
      const endpoint = authMode === 'forgot'
        ? 'forgot-password'
        : authMode === 'reset'
          ? 'reset-password'
          : authMode;
      const body = authMode === 'forgot'
        ? { email: authEmail }
        : authMode === 'reset'
          ? { token: resetToken, password: authPassword }
          : { email: authEmail, password: authPassword };
      const response = await fetch(`${API_BASE}/api/auth/${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || 'Authentication failed');
      if (authMode === 'forgot') {
        setResetToken(data.development_token || '');
        setAuthPassword('');
        setAuthMode('reset');
        setAuthError(data.message || 'Check your email for reset instructions.');
        return;
      }
      if (authMode === 'reset') {
        setAuthError('');
        setResetToken('');
        setAuthPassword('');
        setAuthMode('signin');
        setAuthError(data.message || 'Password updated.');
        return;
      }
      localStorage.setItem('access_token', data.access_token);
      localStorage.setItem('user_email', data.user.email);
      setAccessToken(data.access_token);
      setUserEmail(data.user.email);
      setAuthPassword('');
    } catch (error) {
      setAuthError(error instanceof Error ? error.message : 'Authentication failed');
    } finally {
      setAuthBusy(false);
    }
  };

  const refreshProjects = async () => {
    if (!accessToken) return;
    try {
      const response = await apiFetch(`${API_BASE}/api/projects`);
      if (!response.ok) return;
      const data = await response.json();
      setProjectRows(data.items.map((project: any) => ({
        id: project.id,
        name: project.name,
        status: project.status,
        date: 'Today',
        duration: `${project.scenes.reduce((total: number, scene: Scene) => total + scene.duration, 0)}s`,
        format: project.export_quality || '1080p',
      })));
    } catch {
      // The UI remains usable when the API is offline.
    }
  };

  useEffect(() => {
    refreshProjects();
  }, [accessToken]);

  useEffect(() => {
    if (!currentProjectId || !['Queued', 'Processing'].includes(renderStatus)) return;
    const timer = window.setInterval(async () => {
      try {
        const response = await apiFetch(`${API_BASE}/api/projects/${currentProjectId}`);
        if (!response.ok) return;
        const project = await response.json();
        setRenderStatus(project.status);
        setRenderProgress(project.render_progress || 0);
        setProductionError(project.error_message || '');
        if (project.scenes?.length) {
          setScenes(project.scenes.map((scene: any) => ({
            id: scene.id,
            title: scene.title,
            duration: scene.duration,
            visual: scene.visual,
            caption: scene.caption,
          })));
        }
        if (project.script) setScript(project.script);
        if (project.storage_path && !downloadPath) {
          const videoResponse = await apiFetch(`${API_BASE}/api/projects/${currentProjectId}/download`);
          if (videoResponse.ok) setDownloadPath(URL.createObjectURL(await videoResponse.blob()));
        }
        if (!['Queued', 'Processing'].includes(project.status)) await refreshProjects();
      } catch {
        // Keep polling and surface no extra network noise.
      }
    }, 1200);
    return () => window.clearInterval(timer);
  }, [accessToken, currentProjectId, downloadPath, renderStatus]);

  const saveDraft = async (manageBusy = true) => {
    if (manageBusy) setBusy(true);
    try {
      let projectId = currentProjectId;
      if (!projectId) {
        const response = await apiFetch(`${API_BASE}/api/projects`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            name: 'Untitled AI Video',
            mode: activeMode,
            script,
            aspect_ratio: aspectRatio,
            language,
            voice_name: voiceName,
            export_quality: exportQuality,
          }),
        });
        if (!response.ok) throw new Error((await response.json()).detail || 'Could not create project');
        const project = await response.json();
        projectId = project.id;
        setCurrentProjectId(project.id);
      } else {
        const response = await apiFetch(`${API_BASE}/api/projects/${projectId}`, {
          method: 'PATCH',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            script,
            mode: activeMode,
            aspect_ratio: aspectRatio,
            language,
            voice_name: voiceName,
            export_quality: exportQuality,
          }),
        });
        if (!response.ok) throw new Error((await response.json()).detail || 'Could not save project');
      }
      if (projectId && scenes.length) {
        const sceneResponse = await apiFetch(`${API_BASE}/api/projects/${projectId}/scenes`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ scenes: scenes.map(scene => ({
            title: scene.title, duration: scene.duration, visual: scene.visual,
            caption: scene.caption, transition: 'fade'
          })) }),
        });
        if (!sceneResponse.ok) throw new Error((await sceneResponse.json()).detail || 'Could not save storyboard scenes');
      }
      await refreshProjects();
      setRenderStatus('Draft saved');
      setProductionError('');
      return projectId;
    } catch (error) {
      setProductionError(error instanceof Error ? error.message : 'Could not save project');
      return null;
    } finally {
      if (manageBusy) setBusy(false);
    }
  };

  const generateStoryboard = async () => {
    setBusy(true);
    try {
      const projectId = await saveDraft(false);
      if (!projectId) return;
      const response = await apiFetch(`${API_BASE}/api/projects/${projectId}/generate`, { method: 'POST' });
      if (!response.ok) throw new Error((await response.json()).detail || 'Could not generate storyboard');
      const data = await response.json();
      setScript(data.project.script);
      setScenes(data.project.scenes.map((scene: any) => ({
        id: scene.id,
        title: scene.title,
        duration: scene.duration,
        visual: scene.visual,
        caption: scene.caption,
      })));
      setRenderStatus('Storyboard ready');
      setRenderProgress(0);
      setProductionError('');
      await refreshProjects();
    } catch (error) {
      setProductionError(error instanceof Error ? error.message : 'Storyboard generation failed');
    } finally {
      setBusy(false);
    }
  };

  const renderVideo = async () => {
    setBusy(true);
    try {
      const projectId = currentProjectId || await saveDraft(false);
      if (!projectId) return;
      const response = await apiFetch(`${API_BASE}/api/projects/${projectId}/render`, { method: 'POST' });
      if (!response.ok) throw new Error((await response.json()).detail || 'Could not start render');
      const project = await response.json();
      setRenderStatus(project.status);
      setRenderProgress(project.render_progress || 0);
      setDownloadPath('');
      setProductionError('');
    } catch (error) {
      setProductionError(error instanceof Error ? error.message : 'Could not start render');
    } finally {
      setBusy(false);
    }
  };

  const autoProduce = async () => {
    setProductionError('');
    setBusy(true);
    try {
      const projectId = await saveDraft(false);
      if (!projectId) return;
      const response = await apiFetch(`${API_BASE}/api/projects/${projectId}/auto-produce`, { method: 'POST' });
      if (!response.ok) throw new Error((await response.json()).detail || 'Could not start automatic production');
      const project = await response.json();
      setRenderStatus(project.status);
      setRenderProgress(project.render_progress || 0);
      setDownloadPath('');
      await refreshProjects();
    } catch (error) {
      setProductionError(error instanceof Error ? error.message : 'Automatic production failed');
    } finally {
      setBusy(false);
    }
  };

  const signOut = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user_email');
    if (downloadPath) URL.revokeObjectURL(downloadPath);
    setAccessToken(null);
    setUserEmail('');
    setCurrentProjectId(null);
    setDownloadPath('');
    setProjectRows([]);
  };

  const renderPage = () => {
    if (activePage === 'islamic') {
      return <IslamicStoryMaker onUseStory={(story: string, storyScenes: IslamicScene[]) => {
        setScript(story);
        setScenes(storyScenes.map(scene => ({ id: scene.id, title: scene.title, duration: scene.duration, visual: scene.visual, caption: scene.caption })));
        setLanguage('Bengali');
        setVoiceName('bn-BD-PradeepNeural');
        setAspectRatio('16:9');
        setExportQuality('1080p');
        setCurrentProjectId(null);
        setDownloadPath('');
        setRenderStatus('Storyboard ready');
        setProductionError('');
        setActivePage('create');
      }} />;
    }
    if (activePage === 'videos') {
      return (
        <div className="space-y-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-sky-600 font-medium">Library</p>
              <h2 className="text-3xl font-bold text-slate-900">My Videos</h2>
            </div>
            <button onClick={() => { setActivePage('create'); setCurrentProjectId(null); setScenes(initialScenes); setDownloadPath(''); setRenderStatus('Ready'); }} className="flex items-center gap-2 rounded-xl bg-slate-900 text-white px-4 py-2.5 font-medium shadow-soft">
              <Plus size={16} /> New Project
            </button>
          </div>

          <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-soft">
            <table className="min-w-full text-left">
              <thead className="bg-slate-50 text-slate-600">
                <tr>
                  <th className="px-5 py-4 font-medium">Project</th>
                  <th className="px-5 py-4 font-medium">Status</th>
                  <th className="px-5 py-4 font-medium">Date</th>
                  <th className="px-5 py-4 font-medium">Duration</th>
                  <th className="px-5 py-4 font-medium">Format</th>
                </tr>
              </thead>
              <tbody>
                {projectRows.map((project) => (
                  <tr key={project.id} className="border-t border-slate-200">
                    <td className="px-5 py-4 font-semibold text-slate-800">{project.name}</td>
                    <td className="px-5 py-4">
                      <span className={`inline-flex rounded-full px-2.5 py-1 text-xs font-semibold ${formatStyle[project.status]}`}>
                        {project.status}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-slate-600">{project.date}</td>
                    <td className="px-5 py-4 text-slate-600">{project.duration}</td>
                    <td className="px-5 py-4 text-slate-600">{project.format}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      );
    }

    if (activePage === 'templates') {
      return (
        <div className="space-y-6">
          <div>
            <p className="text-sm text-sky-600 font-medium">Creative Starter Pack</p>
            <h2 className="text-3xl font-bold text-slate-900">Templates</h2>
          </div>
          <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
            {templates.map((template, index) => (
              <div key={template} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
                <div className="mb-4 h-28 rounded-xl gradient-card flex items-center justify-center text-3xl font-bold text-sky-700">
                  {index + 1}
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-semibold text-slate-900">{template}</h3>
                    <p className="text-sm text-slate-500">Ready to customize</p>
                  </div>
                  <button className="rounded-lg bg-sky-100 px-3 py-2 text-sm font-medium text-sky-700">Use</button>
                </div>
              </div>
            ))}
          </div>
        </div>
      );
    }

    if (activePage === 'voices') {
      return (
        <div className="space-y-6">
          <div>
            <p className="text-sm text-violet-600 font-medium">AI Voice Studio</p>
            <h2 className="text-3xl font-bold text-slate-900">AI Voices</h2>
          </div>
          <div className="grid xl:grid-cols-2 gap-4">
            {voices.map((voice) => (
              <div key={voice.name} className={`rounded-2xl border p-5 shadow-soft ${voice.active ? 'border-sky-200 bg-sky-50' : 'border-slate-200 bg-white'}`}>
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-semibold text-slate-900">{voice.name}</h3>
                    <p className="text-sm text-slate-500">{voice.lang} • {voice.style}</p>
                  </div>
                  <button className="rounded-full bg-slate-900 px-3 py-2 text-sm text-white">Preview</button>
                </div>
              </div>
            ))}
          </div>
        </div>
      );
    }

    if (activePage === 'stock') {
      return (
        <div className="space-y-6">
          <div>
            <p className="text-sm text-indigo-600 font-medium">Creative Assets</p>
            <h2 className="text-3xl font-bold text-slate-900">Stock Media</h2>
          </div>
          <div className="grid md:grid-cols-3 gap-4">
            {['Urban Business', 'Product Closeup', 'Nature B-roll', 'Office Lifestyle', 'Travel Footage', 'Lifestyle Story'].map((title, index) => (
              <div key={title} className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-soft">
                <div className="h-32 bg-gradient-to-br from-sky-100 via-indigo-100 to-violet-100 flex items-center justify-center text-xl font-bold text-slate-700">
                  {index + 1}
                </div>
                <div className="p-4">
                  <h3 className="font-semibold text-slate-900">{title}</h3>
                  <p className="mt-1 text-sm text-slate-500">Royalty-free media • HD</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      );
    }

    if (activePage === 'brand') {
      return (
        <div className="space-y-6">
          <div>
            <p className="text-sm text-cyan-600 font-medium">Identity System</p>
            <h2 className="text-3xl font-bold text-slate-900">Brand Kit</h2>
          </div>
          <div className="grid xl:grid-cols-2 gap-6">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
              <h3 className="font-semibold text-slate-900">Brand Colors</h3>
              <div className="mt-4 flex gap-3">
                {['#2563eb', '#7c3aed', '#0f172a', '#f8fafc'].map((color) => (
                  <div key={color} className="flex-1">
                    <div className="h-20 rounded-xl" style={{ background: color }} />
                    <p className="mt-2 text-xs font-medium uppercase text-slate-500">{color}</p>
                  </div>
                ))}
              </div>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
              <h3 className="font-semibold text-slate-900">Logo Settings</h3>
              <p className="mt-3 text-slate-600">Masud AI Video Studio</p>
              <p className="mt-1 text-sm text-slate-500">Tagline: “Turn Your Ideas Into Videos.”</p>
            </div>
          </div>
        </div>
      );
    }

    if (activePage === 'settings') {
      return (
        <div className="space-y-6">
          <div>
            <p className="text-sm text-slate-600 font-medium">Workspace</p>
            <h2 className="text-3xl font-bold text-slate-900">Settings</h2>
          </div>
          <div className="grid gap-4 lg:grid-cols-2">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
              <h3 className="font-semibold text-slate-900">AI integrations</h3>
              <div className="mt-4 space-y-3">
                <div className="flex items-center justify-between rounded-xl bg-slate-50 px-3 py-2 text-sm"><span>OpenAI</span><span className="text-amber-600">Not configured</span></div>
                <div className="flex items-center justify-between rounded-xl bg-slate-50 px-3 py-2 text-sm"><span>ElevenLabs</span><span className="text-amber-600">Demo mode</span></div>
                <div className="flex items-center justify-between rounded-xl bg-slate-50 px-3 py-2 text-sm"><span>FFmpeg</span><span className="text-emerald-600">Ready</span></div>
              </div>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
              <h3 className="font-semibold text-slate-900">Usage</h3>
              <div className="mt-4">
                <div className="flex justify-between text-sm"><span>Free credits</span><span>18 / 30</span></div>
                <div className="mt-2 h-2.5 rounded-full bg-slate-100">
                  <div className="h-full w-[60%] rounded-full bg-gradient-to-r from-sky-500 to-violet-500" />
                </div>
              </div>
            </div>
          </div>
        </div>
      );
    }

    if (activePage === 'profile') {
      return (
        <div className="space-y-6">
          <div>
            <p className="text-sm text-violet-600 font-medium">Account</p>
            <h2 className="text-3xl font-bold text-slate-900">User Profile</h2>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-soft">
            <div className="flex items-center gap-4">
              <div className="flex h-16 w-16 items-center justify-center rounded-full bg-gradient-to-br from-sky-500 to-violet-600 text-lg font-bold text-white">{userEmail.slice(0, 2).toUpperCase()}</div>
              <div>
                <h3 className="text-xl font-semibold text-slate-900">{userEmail}</h3>
                <p className="text-slate-500">Free account</p>
              </div>
            </div>
            <div className="mt-6 grid gap-4 md:grid-cols-3">
              <div className="rounded-xl bg-slate-50 p-4"><p className="text-sm text-slate-500">Projects</p><p className="mt-2 text-2xl font-bold text-slate-900">{projectRows.length}</p></div>
              <div className="rounded-xl bg-slate-50 p-4"><p className="text-sm text-slate-500">Videos</p><p className="mt-2 text-2xl font-bold text-slate-900">{projectRows.filter((project) => project.status === 'Completed').length}</p></div>
              <div className="rounded-xl bg-slate-50 p-4"><p className="text-sm text-slate-500">Plan</p><p className="mt-2 text-2xl font-bold text-slate-900">Free</p></div>
            </div>
          </div>
        </div>
      );
    }

    return (
      <div className="space-y-6">
        <div className="flex flex-col gap-4 xl:flex-row xl:items-center xl:justify-between">
          <div>
            <p className="text-sm text-sky-600 font-medium">Video Creator</p>
            <h2 className="text-3xl font-bold text-slate-900">Create Video</h2>
          </div>
          <div className="flex items-center gap-2 rounded-full bg-slate-100 p-1">
            {[
              { key: 'text', label: 'Text to Video' },
              { key: 'url', label: 'URL to Video' },
              { key: 'blog', label: 'Blog to Video' }
            ].map((tab) => (
              <button
                key={tab.key}
                onClick={() => setActiveMode(tab.key as ModeKey)}
                className={`rounded-full px-4 py-2 text-sm font-medium transition ${
                  activeMode === tab.key ? 'bg-slate-900 text-white shadow' : 'text-slate-600'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>

        <div className="grid gap-6 xl:grid-cols-[1.5fr_0.9fr]">
          <div className="space-y-6">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
              <div className="flex items-center justify-between gap-3 mb-4">
                <div>
                  <h3 className="font-semibold text-slate-900">Script Editor</h3>
                  <p className="text-sm text-slate-500">Write or paste content for AI generation</p>
                </div>
                <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-600">{characterCount} chars</span>
              </div>

              <textarea
                value={script}
                onChange={(e) => setScript(e.target.value)}
                className="h-44 w-full resize-none rounded-xl border border-slate-200 bg-slate-50 p-4 text-slate-700 outline-none ring-0 transition focus:border-sky-400"
                placeholder="Paste your script or article here..."
              />

              <div className="mt-4 flex flex-wrap gap-2">
                <button disabled={busy} onClick={generateStoryboard} className="flex items-center gap-2 rounded-xl bg-sky-600 px-4 py-2 text-sm font-medium text-white shadow-soft disabled:opacity-60">
                  <Wand2 size={16} /> Generate Script
                </button>
                <button disabled={busy} onClick={generateStoryboard} className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 disabled:opacity-60">
                  <Sparkles size={16} /> Rewrite
                </button>
                <button disabled={busy} onClick={() => void saveDraft()} className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 disabled:opacity-60">
                  <Save size={16} /> Save Draft
                </button>
                <button disabled={busy || !script.trim()} onClick={autoProduce} className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-sky-600 px-4 py-2 text-sm font-semibold text-white shadow-soft disabled:opacity-60">
                  <CirclePlay size={16} /> {busy || renderStatus === 'Processing' ? 'Producing…' : 'Auto-create video'}
                </button>
              </div>
              <p className="mt-3 text-sm text-slate-500">
                Status: {renderStatus}{['Queued', 'Processing'].includes(renderStatus) ? ` (${renderProgress}%)` : ''}
              </p>
              {productionError && <p role="alert" className="mt-2 text-sm text-rose-600">{productionError}</p>}
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
              <div className="mb-4 flex items-center justify-between">
                <h3 className="font-semibold text-slate-900">Storyboard</h3>
                <span className="text-sm text-slate-500">Auto-generated scenes</span>
              </div>
              <div className="space-y-3">
                {scenes.map((scene) => (
                  <div key={scene.id} className="flex gap-3 rounded-xl border border-slate-200 bg-slate-50 p-3">
                    <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-gradient-to-br from-sky-500 to-violet-500 font-bold text-white">
                      {scene.id}
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center justify-between gap-2">
                        <p className="font-semibold text-slate-800">{scene.title}</p>
                        <span className="text-xs text-slate-500">{scene.duration}s</span>
                      </div>
                      <p className="mt-1 text-sm text-slate-600">Visual: {scene.visual}</p>
                      <p className="mt-1 text-sm text-slate-500">Caption: {scene.caption}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="space-y-6">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
              <h3 className="font-semibold text-slate-900">AI Settings</h3>
              <div className="mt-4 space-y-4">
                <div>
                  <label className="mb-1 block text-sm font-medium text-slate-700">Voice</label>
                  <select value={voiceName} onChange={(event) => setVoiceName(event.target.value)} className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-slate-700 outline-none focus:border-sky-400">
                    <option value="default">Free system voice (by language)</option>
                    <option value="en-us">English (US)</option>
                    <option value="bn">Bengali (if installed on server)</option>
                  </select>
                </div>
                <div>
                  <label className="mb-1 block text-sm font-medium text-slate-700">Language</label>
                  <select value={language} onChange={(event) => setLanguage(event.target.value)} className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-slate-700 outline-none focus:border-sky-400">
                    <option value="English">English</option>
                    <option value="Bengali">Bengali</option>
                  </select>
                </div>
                <div>
                  <label className="mb-1 block text-sm font-medium text-slate-700">Aspect Ratio</label>
                  <select value={aspectRatio} onChange={(event) => setAspectRatio(event.target.value)} className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-slate-700 outline-none focus:border-sky-400">
                    <option value="16:9">16:9 Landscape</option>
                    <option value="9:16">9:16 Vertical</option>
                    <option value="1:1">1:1 Square</option>
                  </select>
                </div>
                <div>
                  <label className="mb-1 block text-sm font-medium text-slate-700">Export</label>
                  <select value={exportQuality} onChange={(event) => setExportQuality(event.target.value)} className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-slate-700 outline-none focus:border-sky-400">
                    <option value="720p">720p</option>
                    <option value="1080p">1080p</option>
                    <option value="4K">4K</option>
                  </select>
                </div>
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
              <h3 className="font-semibold text-slate-900">Preview</h3>
              <div className="mt-4 overflow-hidden rounded-2xl border border-slate-200 bg-slate-950">
                <div className="relative h-56 bg-gradient-to-br from-slate-900 via-sky-900 to-violet-950 p-4">
                  <div className="absolute inset-0 bg-[radial-gradient(circle_at_center,_rgba(255,255,255,0.2),_transparent_55%)]" />
                  <div className="absolute left-4 top-4 rounded-full bg-white/10 px-2 py-1 text-xs text-white">Scene 1</div>
                  <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/70 to-transparent p-4 text-white">
                    <p className="font-medium">Turn Your Ideas Into Videos.</p>
                  </div>
                </div>
              </div>
              <div className="mt-4 flex items-center justify-between">
                <button className="flex items-center gap-2 rounded-xl bg-slate-900 px-4 py-2.5 text-sm font-medium text-white">
                  <Play size={16} /> Preview
                </button>
                {downloadPath ? (
                  <a href={downloadPath} download className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-sky-600 to-violet-600 px-4 py-2.5 text-sm font-medium text-white">
                    <Download size={16} /> Download MP4
                  </a>
                ) : (
                  <button disabled={busy} onClick={renderVideo} className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-sky-600 to-violet-600 px-4 py-2.5 text-sm font-medium text-white disabled:opacity-60">
                    <Download size={16} /> {renderStatus === 'Processing' || renderStatus === 'Queued' ? `${renderProgress}%` : 'Export MP4'}
                  </button>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  };

  if (!accessToken) {
    return (
      <div className="app-shell flex min-h-screen items-center justify-center p-4">
        <form onSubmit={submitAuth} className="w-full max-w-md rounded-3xl border border-slate-200 bg-white p-8 shadow-soft">
          <div className="mb-6 text-center">
            <div className="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-sky-500 to-violet-500 text-2xl font-bold text-white">M</div>
            <h1 className="text-2xl font-bold text-slate-900">Masud AI Video Studio</h1>
            <p className="mt-1 text-sm text-slate-500">
              {authMode === 'signin'
                ? 'Sign in to your account'
                : authMode === 'signup'
                  ? 'Create a free account'
                  : authMode === 'forgot'
                    ? 'Request password reset'
                    : 'Set a new password'}
            </p>
          </div>
          {authMode !== 'reset' && (
            <>
              <label className="mb-1 block text-sm font-medium text-slate-700" htmlFor="auth-email">Email</label>
              <input
                id="auth-email"
                autoComplete="email"
                type="email"
                required
                value={authEmail}
                onChange={(event) => setAuthEmail(event.target.value)}
                className="mb-4 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 outline-none focus:border-sky-400"
              />
            </>
          )}
          {authMode === 'reset' && (
            <>
              <label className="mb-1 block text-sm font-medium text-slate-700" htmlFor="reset-token">Reset token</label>
              <input
                id="reset-token"
                required
                value={resetToken}
                onChange={(event) => setResetToken(event.target.value)}
                className="mb-4 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 outline-none focus:border-sky-400"
              />
            </>
          )}
          {authMode !== 'forgot' && (
            <>
              <label className="mb-1 block text-sm font-medium text-slate-700" htmlFor="auth-password">{authMode === 'reset' ? 'New password' : 'Password'}</label>
              <input
                id="auth-password"
                autoComplete={authMode === 'signin' ? 'current-password' : 'new-password'}
                type="password"
                minLength={authMode === 'signin' ? 1 : 8}
                maxLength={128}
                required
                value={authPassword}
                onChange={(event) => setAuthPassword(event.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 outline-none focus:border-sky-400"
              />
            </>
          )}
          {authError && <p role="alert" className="mt-3 text-sm text-rose-600">{authError}</p>}
          <button disabled={authBusy} className="mt-5 w-full rounded-xl bg-gradient-to-r from-sky-600 to-violet-600 px-4 py-3 font-semibold text-white disabled:opacity-60">
            {authBusy
              ? 'Please wait…'
              : authMode === 'signin'
                ? 'Sign in'
                : authMode === 'signup'
                  ? 'Create account'
                  : authMode === 'forgot'
                    ? 'Send reset instructions'
                    : 'Update password'}
          </button>
          <p className="mt-4 text-center text-sm text-slate-600">
            {authMode === 'signin' && (
              <>
                <button type="button" onClick={() => { setAuthMode('forgot'); setAuthError(''); }} className="font-semibold text-sky-700">Forgot password?</button>
                <span className="mx-2">•</span>
                <button type="button" onClick={() => { setAuthMode('signup'); setAuthError(''); }} className="font-semibold text-sky-700">Create account</button>
              </>
            )}
            {authMode !== 'signin' && (
              <button type="button" onClick={() => { setAuthMode('signin'); setAuthError(''); setResetToken(''); }} className="font-semibold text-sky-700">Back to sign in</button>
            )}
          </p>
        </form>
      </div>
    );
  }

  return (
    <div className="app-shell p-4 md:p-6">
      <div className="mx-auto max-w-[1600px] overflow-hidden rounded-[28px] border border-slate-200 bg-white/70 shadow-soft">
        <div className="flex min-h-[920px] flex-col xl:flex-row">
          <aside className="sidebar-panel w-full xl:w-72 shrink-0 p-4 md:p-6">
            <div className="mb-8 flex items-center gap-3">
              <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-sky-500 to-violet-500 text-lg font-bold text-white">
                M
              </div>
              <div>
                <h1 className="text-lg font-semibold text-white">Masud AI Video Studio</h1>
                <p className="text-xs text-slate-300">Turn Your Ideas Into Videos.</p>
              </div>
            </div>

            <nav className="space-y-2">
              {navItems.map(({ key, label, icon: Icon }) => (
                <button
                  key={key}
                  onClick={() => setActivePage(key)}
                  className={`flex w-full items-center gap-3 rounded-2xl border px-3 py-3 text-left transition ${
                    activePage === key ? 'nav-link-active text-white border-sky-500/60' : 'border-transparent text-slate-300 hover:bg-slate-800/80 hover:text-white'
                  }`}
                >
                  <Icon size={18} />
                  <span className="font-medium">{label}</span>
                </button>
              ))}
            </nav>

            <div className="mt-8 rounded-2xl border border-slate-700 bg-slate-800/80 p-4">
              <div className="flex items-center justify-between text-slate-200">
                <span className="text-sm font-medium">Usage</span>
                <span className="text-xs text-sky-300">18/30</span>
              </div>
              <div className="mt-4 rounded-2xl border border-slate-700 bg-slate-800/80 p-4">
                <p className="truncate text-sm text-slate-200">{userEmail}</p>
                <button onClick={signOut} className="mt-2 text-sm font-medium text-sky-300 hover:text-white">Sign out</button>
              </div>
              <div className="mt-3 h-2.5 rounded-full bg-slate-700">
                <div className="h-full w-[60%] rounded-full bg-gradient-to-r from-sky-500 to-violet-500" />
              </div>
            </div>
          </aside>

          <main className="flex-1 bg-slate-50/40 p-4 md:p-6 lg:p-8 custom-scroll">
            <header className="mb-6 flex items-center justify-between gap-3">
              <div className="flex items-center gap-3">
                <button className="rounded-xl border border-slate-200 bg-white p-2 text-slate-600 xl:hidden">
                  <PanelLeftOpen size={18} />
                </button>
                <div>
                  <p className="text-sm text-slate-500">Overview</p>
                  <h2 className="text-2xl font-bold text-slate-900">Dashboard</h2>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <div className="hidden items-center gap-2 rounded-xl border border-slate-200 bg-white px-3 py-2 text-slate-600 md:flex">
                  <Search size={16} />
                  <span className="text-sm">Search projects</span>
                </div>
                <button disabled={busy} onClick={renderVideo} className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-sky-600 to-violet-600 px-4 py-2.5 text-sm font-semibold text-white shadow-soft disabled:opacity-60">
                  <CirclePlay size={16} /> {renderStatus === 'Processing' || renderStatus === 'Queued' ? `Rendering ${renderProgress}%` : 'Render Video'}
                </button>
              </div>
            </header>

            <div className="mb-6 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
              {[
                { label: 'Active projects', value: '12', icon: FolderOpen, accent: 'sky' },
                { label: 'Render queue', value: '4', icon: ListVideo, accent: 'violet' },
                { label: 'AI voices', value: '9', icon: Languages, accent: 'cyan' },
                { label: 'Avg. watch time', value: '1m 42s', icon: TrendingUp, accent: 'indigo' }
              ].map(({ label, value, icon: Icon, accent }) => (
                <div key={label} className="rounded-2xl border border-slate-200 bg-white p-4 shadow-soft">
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-slate-500">{label}</span>
                    <div className={`rounded-xl bg-${accent}-100 p-2 text-${accent}-600`}>
                      <Icon size={18} />
                    </div>
                  </div>
                  <div className="mt-4 text-3xl font-bold text-slate-900">{value}</div>
                </div>
              ))}
            </div>

            {renderPage()}
          </main>
        </div>
      </div>
    </div>
  );
}

export default App;
