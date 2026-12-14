from django.db import models
import uuid
from django.core.exceptions import ValidationError



# Create your models here.


class DeviceType(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Device(models.Model):
    name = models.CharField(max_length=50, unique=True)
    device_id = models.UUIDField(default=uuid.uuid4)
    device_type = models.ForeignKey(DeviceType, on_delete=models.CASCADE, null=True)
    is_itself = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['is_itself'],
                condition=models.Q(is_itself=True),
                name='unique_is_itself_device',
            )
        ]
    
    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.is_itself and Device.objects.filter(is_itself=True).exclude(pk=self.pk).exists():
            raise ValidationError("A Device already exists that is a reference to itself.  Device was not saved.")
 

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)  #No self as parameter to allow updates.
        print('Im about to create the read function if it doesnt exist')
        Function.objects.get_or_create(
            device=self,
            name='read_functions',
            defaults={
                'read_write': Function.ReadWriteChoices.READ,
                'active': True,
                'args': [],
                'remote': True,
                'asyncro': False,
            },
        )

class Function(models.Model):

    class ReadWriteChoices(models.IntegerChoices):
        NONE = 0
        READ = 1
        WRITE = 2
    name = models.CharField(max_length=100)
    args = models.JSONField(default=[], blank=True)  # Dictionary of the args and kwargs
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='functions')
    remote = models.BooleanField(default=False)
    asyncro = models.BooleanField(default=False)
    response_timeout = models.IntegerField(default=10)
    active = models.BooleanField(default=True)
    read_write = models.IntegerField(default=ReadWriteChoices.NONE, choices=ReadWriteChoices.choices)
    

    class Meta:
        #unique_together = ('name', 'device')
        models.UniqueConstraint(fields=['name', 'device'], name='unique_function_per_device')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.value = 'not queried'

    def __str__(self):
        return str(self.device) + ' : ' + self.name

    def save(self, *args, **kwargs):
        # self.full_clean()
        if self.args is None:
            self.args = []
        super(Function, self).save(*args, **kwargs)


class ScheduledCommand(models.Model):
    function = models.ForeignKey(Function, on_delete=models.CASCADE)
    args = models.JSONField(null=models.CASCADE)
    asyncro = models.BooleanField(default=False)
    job_id = models.UUIDField(default=uuid.uuid4)
    interval_number = models.IntegerField(default=1)
    interval = models.CharField(max_length=20)
    at = models.CharField(max_length=5, null=True)
    run_once = models.BooleanField(default=False)
    active = models.BooleanField(default=True)

    def run(self):
        cmd = Command()
        cmd.function = self.function
        cmd.args = self.args
        cmd.asyncro = self.asyncro
        cmd.schedule = self
        cmd.run()


class Command(models.Model):
    function = models.ForeignKey(Function, on_delete=models.CASCADE)
    schedule = models.ForeignKey(ScheduledCommand, on_delete=models.CASCADE, null=True)
    args = models.JSONField(null=True)  # Dictionary of the values of args
    executed = models.BooleanField(default=False)
    start = models.DateTimeField(null=True)
    end = models.DateTimeField(null=True)
    return_message = models.JSONField(null=True)
    # asyncro = models.BooleanField(default=False)
