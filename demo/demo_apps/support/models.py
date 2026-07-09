from django.db import models


class Ticket(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        PENDING = "pending", "Pending"
        CLOSED = "closed", "Closed"

    external_id = models.CharField(max_length=32, unique=True)
    title = models.CharField(max_length=150)
    email = models.EmailField()
    status = models.CharField(max_length=16, choices=Status.choices)

    class Meta:
        ordering = ["external_id"]

    def __str__(self) -> str:
        return self.external_id


class TicketNote(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self) -> str:
        return f"Note for {self.ticket.external_id}"
