from django.contrib.auth.models import AbstractUser
from django.db import models

from .managers import UserManager


class User(AbstractUser):
    class Roles(models.TextChoices):
        CUSTOMER = "customer", "Customer"
        ORGANIZER = "organizer", "Organizer"
        ADMIN = "admin", "Admin"

    role = models.CharField(
        max_length=20,
        choices=Roles.choices,
        default=Roles.CUSTOMER,
        db_index=True,
        help_text="Designates the User's role for access control and permissions.",
    )
    # Remove the username field since we are using email as the unique identifier
    username = None
    email = models.EmailField(
        unique=True,
        db_index=True,
        help_text="The email address of the user, used for login and communication.",
    )
    mobile = models.CharField(
        max_length=15,
        unique=True,
        db_index=True,
        help_text="The mobile number of the user, used for contact and verification.",
    )
    full_name = models.CharField(
        max_length=50, help_text="The full name of the user, used for display purposes."
    )
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["mobile", "full_name"]

    objects = UserManager()

    @property
    def is_customer(self) -> bool:
        return self.role == self.Roles.CUSTOMER

    @property
    def is_organizer(self) -> bool:
        return self.role == self.Roles.ORGANIZER

    @property
    def is_admin(self) -> bool:
        return self.role == self.Roles.ADMIN or self.is_staff

    def __str__(self):
        return f"{self.email} ({self.role})"
