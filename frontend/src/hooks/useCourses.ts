'use client';

import { useState, useEffect, useCallback } from 'react';
import { coursesApi, CoursesListParams } from '@/lib/api';
import type { CourseShort, Course, PaginatedResponse } from '@/types/course';

// ─── useCourses — список курсов с фильтрами ───────────────────────────────────

interface UseCoursesReturn {
  data: PaginatedResponse<CourseShort> | null;
  loading: boolean;
  error: string | null;
  fetchCourses: (filters?: CoursesListParams) => Promise<void>;
}

export function useCourses(initialFilters?: CoursesListParams): UseCoursesReturn {
  const [data, setData] = useState<PaginatedResponse<CourseShort> | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchCourses = useCallback(async (filters?: CoursesListParams) => {
    setLoading(true);
    setError(null);
    try {
      const result = await coursesApi.list(filters ?? initialFilters);
      setData(result);
    } catch (err: unknown) {
      const msg =
        err && typeof err === 'object' && 'detail' in err
          ? String((err as { detail: unknown }).detail)
          : 'Не удалось загрузить курсы.';
      setError(msg);
    } finally {
      setLoading(false);
    }
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    fetchCourses(initialFilters);
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  return { data, loading, error, fetchCourses };
}

// ─── useCourse — один курс по slug ────────────────────────────────────────────

interface UseCourseReturn {
  data: Course | null;
  loading: boolean;
  error: string | null;
  fetchCourse: (slug: string) => Promise<void>;
}

export function useCourse(slug?: string): UseCourseReturn {
  const [data, setData] = useState<Course | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchCourse = useCallback(async (courseSlug: string) => {
    setLoading(true);
    setError(null);
    try {
      const result = await coursesApi.getBySlug(courseSlug);
      setData(result);
    } catch (err: unknown) {
      const msg =
        err && typeof err === 'object' && 'detail' in err
          ? String((err as { detail: unknown }).detail)
          : 'Не удалось загрузить курс.';
      setError(msg);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (slug) {
      fetchCourse(slug);
    }
  }, [slug]); // eslint-disable-line react-hooks/exhaustive-deps

  return { data, loading, error, fetchCourse };
}
