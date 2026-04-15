export type ProgressStatus = 'not_started' | 'in_progress' | 'completed';

export interface CourseRef {
  id: number;
  title: string;
  slug: string;
}

export interface LessonRef {
  id: number;
  title: string;
  order: number;
}

export interface UserProgress {
  id: number;
  lesson: LessonRef;
  course: CourseRef;
  status: ProgressStatus;
  completed_at: string | null;
}

export interface Achievement {
  id: number;
  title: string;
  description: string;
  icon: string;
  earned: boolean;
  earned_at: string | null;
}

export interface SubmitResult {
  passed: boolean;
  status: ProgressStatus;
  stdout: string;
  stderr: string;
  run_status: 'ok' | 'error';
}

export interface RunCodeResult {
  stdout: string;
  stderr: string;
  status: 'ok' | 'error';
}
