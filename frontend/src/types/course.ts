import type { UserShort } from './user';

export type CourseLevel = 'beginner' | 'intermediate' | 'advanced';
export type CourseLanguage = 'python' | 'javascript';

export interface Tag {
  id: number;
  name: string;
}

export interface CourseShort {
  id: number;
  title: string;
  slug: string;
  level: CourseLevel;
  language: CourseLanguage;
  cover_image: string | null;
  author: UserShort;
  created_at: string;
}

export interface Course {
  id: number;
  title: string;
  slug: string;
  description: string;
  cover_image: string | null;
  author: UserShort;
  level: CourseLevel;
  language: CourseLanguage;
  tags: Tag[];
  is_published: boolean;
  created_at: string;
  updated_at: string;
}

export interface CourseEnrollment {
  id: number;
  user: number;
  course: number;
  enrolled_at: string;
  completed_at: string | null;
}

export interface Hint {
  id: number;
  order: number;
  text: string;
}

export interface CodeTask {
  id: number;
  description: string;
  starter_code: string;
  expected_output: string;
  language: CourseLanguage;
}

export interface LessonShort {
  id: number;
  title: string;
  order: number;
  created_at: string;
}

export interface Lesson {
  id: number;
  course: number;
  title: string;
  order: number;
  content_markdown: string;
  is_published: boolean;
  created_at: string;
  updated_at: string;
  code_tasks: CodeTask[];
  hints: Hint[];
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}
