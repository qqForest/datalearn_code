import { getAccessToken, getRefreshToken, setTokens, clearTokens } from './auth';
import type { User } from '@/types/user';
import type { CourseShort, Course, LessonShort, Lesson, PaginatedResponse } from '@/types/course';
import type { UserProgress, Achievement, SubmitResult, RunCodeResult } from '@/types/progress';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// ─── Базовый клиент ────────────────────────────────────────────────────────────

interface RequestOptions {
  method?: string;
  body?: unknown;
  isFormData?: boolean;
  skipAuth?: boolean;
}

let isRefreshing = false;
// token=null сигнализирует провал рефреша — колбэк должен отклонить промис без запроса
let refreshQueue: Array<(token: string | null) => Promise<void>> = [];

async function refreshAccessToken(): Promise<string | null> {
  const refresh = getRefreshToken();
  if (!refresh) return null;

  const res = await fetch(`${API_URL}/api/auth/refresh/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh }),
  });

  if (!res.ok) {
    clearTokens();
    return null;
  }

  const data = await res.json();
  setTokens(data.access, refresh);
  return data.access;
}

async function request<T>(endpoint: string, options: RequestOptions = {}): Promise<T> {
  const { method = 'GET', body, isFormData = false, skipAuth = false } = options;

  // FIX: вынесены в функции — buildHeaders и buildBody используются
  // и в основном запросе, и в retry-запросах из очереди
  const buildHeaders = (accessToken?: string): Record<string, string> => {
    const headers: Record<string, string> = {};
    if (!isFormData) headers['Content-Type'] = 'application/json';
    if (!skipAuth) {
      const token = accessToken ?? getAccessToken();
      if (token) headers['Authorization'] = `Bearer ${token}`;
    }
    return headers;
  };

  const buildBody = (): FormData | string | undefined => {
    if (isFormData) return body as FormData;
    if (body !== undefined) return JSON.stringify(body);
    return undefined;
  };

  // FIX: parseResponse обрабатывает 204 и non-JSON ошибки в одном месте
  const parseResponse = async <R>(res: Response): Promise<R> => {
    if (res.status === 204) return undefined as R;
    if (!res.ok) {
      let error: unknown;
      try {
        error = await res.json();
      } catch {
        error = { detail: `HTTP ${res.status}` };
      }
      throw error;
    }
    return res.json() as Promise<R>;
  };

  const doFetch = (accessToken?: string) =>
    fetch(`${API_URL}${endpoint}`, {
      method,
      headers: buildHeaders(accessToken),
      body: buildBody(),
    });

  const res = await doFetch();

  if (res.status === 401 && !skipAuth) {
    // Параллельные запросы встают в очередь пока идёт рефреш
    if (isRefreshing) {
      return new Promise<T>((resolve, reject) => {
        refreshQueue.push(async (token: string | null) => {
          if (token === null) {
            reject({ detail: 'Сессия истекла. Войдите снова.' });
            return;
          }
          try {
            const retryRes = await doFetch(token);
            resolve(await parseResponse<T>(retryRes));
          } catch (err) {
            reject(err);
          }
        });
      });
    }

    isRefreshing = true;
    let newToken: string | null = null;

    // FIX: try/finally гарантирует сброс isRefreshing даже при исключении
    try {
      newToken = await refreshAccessToken();
    } finally {
      isRefreshing = false;
    }

    if (newToken) {
      // Разблокируем очередь с новым токеном
      const queued = refreshQueue.splice(0);
      queued.forEach((cb) => cb(newToken!));
      // Повторяем оригинальный запрос с новым токеном
      return parseResponse<T>(await doFetch(newToken));
    } else {
      // FIX: передаём null — колбэки сами отклоняют промисы без лишних запросов
      const queued = refreshQueue.splice(0);
      queued.forEach((cb) => cb(null));
      throw { detail: 'Сессия истекла. Войдите снова.' };
    }
  }

  return parseResponse<T>(res);
}

// ─── Auth API ─────────────────────────────────────────────────────────────────

export interface LoginData { username: string; password: string; }
export interface RegisterData { username: string; email: string; password: string; password2: string; }

export const authApi = {
  register: (data: RegisterData) =>
    request<{ user: User; access: string; refresh: string }>('/api/auth/register/', {
      method: 'POST', body: data, skipAuth: true,
    }),
  login: (data: LoginData) =>
    request<{ access: string; refresh: string }>('/api/auth/login/', {
      method: 'POST', body: data, skipAuth: true,
    }),
  refresh: (refresh: string) =>
    request<{ access: string }>('/api/auth/refresh/', {
      method: 'POST', body: { refresh }, skipAuth: true,
    }),
  logout: (refresh: string) =>
    request<void>('/api/auth/logout/', { method: 'POST', body: { refresh } }),
};

// ─── Users API ────────────────────────────────────────────────────────────────

export interface UsersListParams { role?: string; search?: string; }
export interface UpdateUserData {
  email?: string; first_name?: string; last_name?: string;
  avatar?: string; bio?: string;
}

export const usersApi = {
  me: () => request<User>('/api/users/me/'),
  updateMe: (data: UpdateUserData) =>
    request<User>('/api/users/me/', { method: 'PATCH', body: data }),
  // FIX: фильтруем undefined-значения — раньше ?role=undefined попадало на бэкенд
  list: (params?: UsersListParams) => {
    const qs = new URLSearchParams(
      Object.fromEntries(
        Object.entries(params ?? {}).filter(([, v]) => v !== undefined)
      ) as Record<string, string>
    ).toString();
    return request<PaginatedResponse<User>>(`/api/users/${qs ? `?${qs}` : ''}`);
  },
  getById: (id: number) => request<User>(`/api/users/${id}/`),
  update: (id: number, data: UpdateUserData) =>
    request<User>(`/api/users/${id}/`, { method: 'PATCH', body: data }),
  delete: (id: number) => request<void>(`/api/users/${id}/`, { method: 'DELETE' }),
};

// ─── Courses API ──────────────────────────────────────────────────────────────

export interface CoursesListParams {
  level?: string; language?: string; search?: string; page?: number;
}
export interface CourseCreateData {
  title: string; description: string; level: string;
  language: string; cover_image?: string; is_published?: boolean; tags?: number[];
}

export const coursesApi = {
  list: (params?: CoursesListParams) => {
    const qs = new URLSearchParams(
      Object.fromEntries(
        Object.entries(params ?? {}).filter(([, v]) => v !== undefined).map(([k, v]) => [k, String(v)])
      )
    ).toString();
    return request<PaginatedResponse<CourseShort>>(`/api/courses/${qs ? `?${qs}` : ''}`);
  },
  getBySlug: (slug: string) => request<Course>(`/api/courses/${slug}/`),
  create: (data: CourseCreateData) =>
    request<Course>('/api/courses/', { method: 'POST', body: data }),
  update: (slug: string, data: Partial<CourseCreateData>) =>
    request<Course>(`/api/courses/${slug}/`, { method: 'PATCH', body: data }),
  delete: (slug: string) =>
    request<void>(`/api/courses/${slug}/`, { method: 'DELETE' }),
  enroll: (slug: string) =>
    request<{ detail: string }>(`/api/courses/${slug}/enroll/`, { method: 'POST' }),
};

// ─── Lessons API ──────────────────────────────────────────────────────────────

export interface SubmitData { code: string; code_task_id?: number; }

export const lessonsApi = {
  list: (courseSlug: string) =>
    request<PaginatedResponse<LessonShort>>(`/api/courses/${courseSlug}/lessons/`),
  getById: (courseSlug: string, lessonId: number) =>
    request<Lesson>(`/api/courses/${courseSlug}/lessons/${lessonId}/`),
  submit: (lessonId: number, data: SubmitData) =>
    request<SubmitResult>(`/api/lessons/${lessonId}/submit/`, { method: 'POST', body: data }),
};

// ─── Code Runner API ──────────────────────────────────────────────────────────

export interface RunCodeData { code: string; language: string; }

export const codeRunnerApi = {
  runCode: (data: RunCodeData) =>
    request<RunCodeResult>('/api/run-code/', { method: 'POST', body: data }),
};

// ─── Progress API ─────────────────────────────────────────────────────────────

export const progressApi = {
  getProgress: (courseSlug?: string) => {
    const qs = courseSlug ? `?course=${courseSlug}` : '';
    return request<PaginatedResponse<UserProgress>>(`/api/progress/${qs}`);
  },
  getAchievements: () => request<PaginatedResponse<Achievement>>('/api/achievements/'),
};

// ─── Uploads API ──────────────────────────────────────────────────────────────

export const uploadsApi = {
  uploadFile: (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return request<{ id: number; file: string; file_type: string }>('/api/upload/', {
      method: 'POST', body: formData, isFormData: true,
    });
  },
};
