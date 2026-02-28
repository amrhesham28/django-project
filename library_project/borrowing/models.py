from django.db import models
from django.conf import settings
from datetime import timedelta
from django.utils import timezone


class Borrow(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='borrows')
    book = models.ForeignKey('books.Book', on_delete=models.CASCADE, related_name='borrows')
    borrow_date = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField()
    return_date = models.DateTimeField(blank=True, null=True)
    STATUS_CHOICES = [
        ('on_time', 'On Time'),
        ('late', 'Late'),
    ]
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='on_time')

    class Meta:
        ordering = ['-borrow_date']
        verbose_name_plural = 'Borrows'

    def __str__(self):
        return f"{self.student.username} → {self.book.title}"

    def save(self, *args, **kwargs):
        if not self.due_date:
            self.due_date = timezone.now() + timedelta(days=14)
        super().save(*args, **kwargs)

    @property
    def is_overdue(self):
        if self.return_date:
            return False
        return timezone.now() > self.due_date

    @property
    def days_remaining(self):
        if self.return_date:
            return 0
        delta = (self.due_date - timezone.now()).days
        return max(delta, 0)
