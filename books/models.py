
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import (
    RegexValidator,
    MinValueValidator,
    MaxValueValidator
)
from django.core.exceptions import ValidationError
import os


# Profile image validation
def validate_avatar(image):
    if image.size > 2 * 1024 * 1024:
        raise ValidationError("Image must not exceed 2 MB.")

    ext = os.path.splitext(image.name)[1].lower()

    if ext not in ['.jpg', '.jpeg', '.png']:
        raise ValidationError("Only JPG, JPEG and PNG images are allowed.")


# User profile
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        validators=[validate_avatar]
    )

    def __str__(self):
        return self.user.username


# Book listing
class Book(models.Model):

    STATUS_CHOICES = [
        ('Available', 'Available'),
        ('Reserved', 'Reserved'),
        ('Borrowed', 'Borrowed'),
    ]

    title = models.CharField(max_length=200)

    author = models.CharField(max_length=150)

    isbn = models.CharField(
        max_length=13,
        validators=[
            RegexValidator(
                regex=r'^(\d{9}[\dXx]|\d{13})$',
                message="Enter a valid 10 or 13 digit ISBN."
            )
        ]
    )

    edition = models.PositiveIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(100)
        ]
    )

    copies = models.PositiveIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(20)
        ]
    )

    description = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Available'
    )

    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='books'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# Borrowing and exchange inquiries

class Inquiry(models.Model):
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='inquiries'
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    message = models.TextField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Inquiry for {self.book.title} by {self.sender.username}"
