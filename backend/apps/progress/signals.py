from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.courses.models import CourseEnrollment
from apps.progress.models import UserProgress
from apps.progress.services import award_achievement_if_eligible


@receiver(post_save, sender=UserProgress)
def on_user_progress_save(sender, instance, **kwargs):
    if instance.status != "completed":
        return
    count = UserProgress.objects.filter(
        user=instance.user, status="completed"
    ).count()
    if count == 1:
        award_achievement_if_eligible(instance.user, "first_lesson")


@receiver(post_save, sender=CourseEnrollment)
def on_course_enrollment_save(sender, instance, created, **kwargs):
    if created:
        award_achievement_if_eligible(instance.user, "first_course")
