export interface Tag {
  id: number;
  name: string;
  slug: string;
}

export interface CourseList {
  id: number;
  title: string;
  slug: string;
  level: string;
  language: string;
  cover_image: string | null;
  tags: Tag[];
  created_at: string;
}

export interface CourseAuthor {
  id: number;
  username: string;
  avatar: string | null;
}

export interface Course extends CourseList {
  description: string;
  author: CourseAuthor;
  is_published: boolean;
  lessons_count: number;
  updated_at: string;
}

export interface CourseCreateUpdate {
  title: string;
  slug: string;
  description?: string;
  cover_image?: string | null;
  level: string;
  language: string;
  tags?: number[];
  is_published?: boolean;
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export const LEVEL_CHOICES = [
  { value: "beginner", label: "Начинающий" },
  { value: "intermediate", label: "Средний" },
  { value: "advanced", label: "Продвинутый" },
] as const;

export const LANGUAGE_CHOICES = [
  { value: "python", label: "Python" },
  { value: "javascript", label: "JavaScript" },
  { value: "sql", label: "SQL" },
] as const;
