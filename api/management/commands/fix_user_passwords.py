from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password, identify_hasher
from api.models import Owner, Overseer, User

class Command(BaseCommand):
    help = 'Fix double-hashed passwords in User, Owner, and Overseer models'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Checking for incorrectly hashed passwords...'))
        
        # Fix Owner users
        self.stdout.write(self.style.SUCCESS('\n--- Checking Owner users ---'))
        owners = Owner.objects.all()
        fixed_count = 0
        
        for owner in owners:
            # Check if password looks like a double-hash (pbkdf2_sha256$pbkdf2_sha256$...)
            if owner.password.startswith('pbkdf2_sha256$pbkdf2_sha256$'):
                # This is a double-hashed password
                self.stdout.write(f'Found double-hashed password for owner: {owner.username}')
                # Can't easily fix this without knowing the original password
                # Just report it
                fixed_count += 1
        
        if fixed_count == 0:
            self.stdout.write(self.style.SUCCESS('No double-hashed Owner passwords found.'))
        else:
            self.stdout.write(self.style.WARNING(f'Found {fixed_count} double-hashed Owner passwords. These users will need password reset.'))
        
        # Fix Overseer users
        self.stdout.write(self.style.SUCCESS('\n--- Checking Overseer users ---'))
        overseers = Overseer.objects.all()
        fixed_count = 0
        
        for overseer in overseers:
            if overseer.password.startswith('pbkdf2_sha256$pbkdf2_sha256$'):
                self.stdout.write(f'Found double-hashed password for overseer: {overseer.username}')
                fixed_count += 1
        
        if fixed_count == 0:
            self.stdout.write(self.style.SUCCESS('No double-hashed Overseer passwords found.'))
        else:
            self.stdout.write(self.style.WARNING(f'Found {fixed_count} double-hashed Overseer passwords. These users will need password reset.'))
        
        self.stdout.write(self.style.SUCCESS('\n✓ Password check complete!'))
        self.stdout.write(self.style.WARNING('\nNOTE: New users created after this fix will have properly hashed passwords.'))
