"use client";

import Link from "next/link";
import { getMediaUrl } from "@/lib/api";
import { LANGUAGE_CHOICES, LEVEL_CHOICES } from "@/types/course";
import type { CourseList } from "@/types/course";

interface CourseCardProps {
  course: CourseList;
}

function getLevelLabel(value: string): string {
  return LEVEL_CHOICES.find((c) => c.value === value)?.label ?? value;
}

function getLanguageLabel(value: string): string {
  return LANGUAGE_CHOICES.find((c) => c.value === value)?.label ?? value;
}

export function CourseCard({ course }: CourseCardProps) {
  const coverUrl = getMediaUrl(course.cover_image);

  return (
    <Link
      href={`/courses/${course.id}`}
      className="block rounded-lg border border-gray-200 bg-white shadow-sm transition hover:shadow-md dark:border-gray-700 dark:bg-gray-800"
    >
      <div className="aspect-video w-full overflow-hidden rounded-t-lg bg-gray-100 dark:bg-gray-700">
        {coverUrl ? (
          <img
            src={coverUrl}
            alt=""
            className="h-full w-full object-cover"
          />
        ) : (
          <div className="flex h-full w-full items-center justify-center text-gray-400">
            Нет обложки
          </div>
        )}
      </div>
      <div className="p-4">
        <h3 className="font-semibold text-gray-900 dark:text-white">
          {course.title}
        </h3>
        <div className="mt-2 flex flex-wrap gap-2 text-sm text-gray-500 dark:text-gray-400">
          <span>{getLevelLabel(course.level)}</span>
          <span>·</span>
          <span>{getLanguageLabel(course.language)}</span>
        </div>
        {course.tags?.length > 0 && (
          <div className="mt-2 flex flex-wrap gap-1">
            {course.tags.map((tag) => (
              <span
                key={tag.id}
                className="rounded bg-gray-100 px-2 py-0.5 text-xs text-gray-600 dark:bg-gray-700 dark:text-gray-300"
              >
                {tag.name}
              </span>
            ))}
          </div>
        )}
      </div>
    </Link>
  );
}
