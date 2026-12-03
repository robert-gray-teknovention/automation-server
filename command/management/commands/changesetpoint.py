from django.core.management.base import BaseCommand

from django.conf import settings
import schedule
import time
import json
print(settings.SYSTEM)


class Command(BaseCommand):
    help = 'This command sets thermometer setpoint of Torrey Pine House.'
    from automation.factories import commander
    from command.models import Command, Function
    def change_setpoint(self, setpoint=50):
        print("Changing Setpoint now as per schedule.")
        cmd = self.Command()
        cmd.function = self.Function.objects.get(id=7)
        cmd.args = [setpoint] # Desired Setpoint
        self.commander.run_remote(cmd, self.commander.finished)

    def handle(self, *args, **kwargs):
        print("We are ready to change day of week setpoints.")
        # functions = Import_module('controller.functions')
        schedule.every(1).minutes.do(self.change_setpoint, 61)
        while True:
            schedule.run_pending()
            time.sleep(1)  