import { getAccessToken } from "./auth";
import type {
  Course,
  CourseCreateUpdate,
  CourseList,
  PaginatedResponse,
} from "@/types/course";

function getApiBaseUrl(): string {
  return typeof process !== "undefined" && process.env?.NEXT_PUBLIC_API_URL
    ? process.env.NEXT_PUBLIC_API_URL
    : "http://localhost:8000/api";
}

export function getMediaUrl(path: string | null): string | null {
  if (!path) return null;
  if (path.startsWith("http")) return path;
  const base = getApiBaseUrl().replace(/\/api\/?$/, "");
  return `${base}${path.startsWith("/") ? path : `/${path}`}`;
}

async function getHeaders(authenticated = false): Promise<HeadersInit> {
  const headers: HeadersInit = {
    "Content-Type": "application/json",
  };
  if (authenticated) {
    const token = getAccessToken();
    if (token) {
      (headers as Record<string, string>)["Authorization"] = `Bearer ${token}`;
    }
  }
  return headers;
}

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const text = await response.text();
    let detail = response.statusText;
    try {
      const data = JSON.parse(text);
      detail = data.detail ?? data.message ?? JSON.stringify(data);
    } catch {
      detail = text || detail;
    }
    throw new Error(detail);
  }
  if (response.status === 204) return undefined as T;
  return response.json();
}

export interface CoursesListParams {
  level?: string;
  language?: string;
  search?: string;
  is_published?: boolean;
  tags?: string;
  page?: number;
}

export async function getCourses(
  params?: CoursesListParams,
  authenticated = false
): Promise<PaginatedResponse<CourseList>> {
  const url = new URL(`${getApiBaseUrl()}/courses/`);
  if (params) {
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== "") {
        url.searchParams.set(key, String(value));
      }
    });
  }
  const response = await fetch(url.toString(), {
    headers: await getHeaders(authenticated),
  });
  return handleResponse<PaginatedResponse<CourseList>>(response);
}

export async function getCourse(
  id: number,
  authenticated = false
): Promise<Course> {
  const response = await fetch(`${getApiBaseUrl()}/courses/${id}/`, {
    headers: await getHeaders(authenticated),
  });
  return handleResponse<Course>(response);
}

export async function createCourse(
  data: CourseCreateUpdate
): Promise<Course> {
  const response = await fetch(`${getApiBaseUrl()}/courses/`, {
    method: "POST",
    headers: await getHeaders(true),
    body: JSON.stringify(data),
  });
  return handleResponse<Course>(response);
}

export async function updateCourse(
  id: number,
  data: Partial<CourseCreateUpdate>
): Promise<Course> {
  const response = await fetch(`${getApiBaseUrl()}/courses/${id}/`, {
    method: "PATCH",
    headers: await getHeaders(true),
    body: JSON.stringify(data),
  });
  return handleResponse<Course>(response);
}

export async function deleteCourse(id: number): Promise<void> {
  const response = await fetch(`${getApiBaseUrl()}/courses/${id}/`, {
    method: "DELETE",
    headers: await getHeaders(true),
  });
  await handleResponse<void>(response);
}

export async function enrollCourse(id: number): Promise<void> {
  const response = await fetch(`${getApiBaseUrl()}/courses/${id}/enroll/`, {
    method: "POST",
    headers: await getHeaders(true),
  });
  await handleResponse<void>(response);
}
