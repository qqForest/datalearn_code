import Link from 'next/link';
import Image from 'next/image';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardFooter } from '@/components/ui/card';
import { cn } from '@/lib/utils';
import type { CourseShort, CourseLevel } from '@/types/course';

const levelLabels: Record<CourseLevel, string> = {
  beginner: 'Начинающий',
  intermediate: 'Средний',
  advanced: 'Продвинутый',
};

const levelVariants: Record<CourseLevel, 'success' | 'warning' | 'destructive'> = {
  beginner: 'success',
  intermediate: 'warning',
  advanced: 'destructive',
};

interface CourseCardProps {
  course: CourseShort;
  className?: string;
}

export function CourseCard({ course, className }: CourseCardProps) {
  return (
    <Link href={`/courses/${course.slug}`} className="block h-full">
      <Card className={cn('h-full overflow-hidden transition-shadow hover:shadow-md', className)}>
        <div className="relative h-40 w-full bg-muted">
          {course.cover_image ? (
            <Image
              src={course.cover_image}
              alt={course.title}
              fill
              className="object-cover"
              sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
            />
          ) : (
            <div className="flex h-full items-center justify-center text-muted-foreground text-sm">
              Нет обложки
            </div>
          )}
        </div>

        <CardContent className="pt-4">
          <div className="mb-2 flex items-center gap-2">
            <Badge variant={levelVariants[course.level]}>
              {levelLabels[course.level]}
            </Badge>
            <Badge variant="outline" className="capitalize">
              {course.language}
            </Badge>
          </div>
          <h3 className="line-clamp-2 font-semibold leading-tight">{course.title}</h3>
        </CardContent>

        <CardFooter className="text-xs text-muted-foreground">
          {course.author.avatar && (
            <img
              src={course.author.avatar}
              alt={course.author.username}
              className="mr-2 h-5 w-5 rounded-full object-cover"
            />
          )}
          <span>{course.author.username}</span>
        </CardFooter>
      </Card>
    </Link>
  );
}
